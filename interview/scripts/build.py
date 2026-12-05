#!/usr/bin/env python3
"""Extract the local PDF collection and reproducibly build SQLite + JSON.

Run from the project root: python interview/scripts/build.py
PDF/OCR dependencies are only needed for --extract; rebuilding uses stdlib only.
"""
import argparse
import bisect
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import unicodedata
from paths import (SOURCES_DIR, PROJECT_DIR, EXTRACTED_DIR, QUESTIONS_DIR,
                   OVERRIDES_PATH, DATABASE_PATH, SCHEMA_PATH, REPORT_PATH, load_catalog)

CATALOG = load_catalog()
COLLECTION_YEAR = CATALOG['collection_year']
TOPICS = [(s['id'], s['name'], s['file']) for s in CATALOG['sources']]


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary=path.with_name(path.name+'.tmp')
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temporary.replace(path)


def normalize(text):
    text = unicodedata.normalize('NFKC', text)
    # Preserve line breaks, code indentation and mathematical glyphs.
    return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', text).strip()


def clean_page(text, topic):
    lines = []
    source_lines = normalize(text).splitlines()
    for position,line in enumerate(source_lines):
        s = line.strip()
        if not s:
            lines.append('')
            continue
        if (topic in ('linear-algebra','reinforcement-learning') and
                position == len(source_lines)-1 and s.isdigit()):
            continue
        if topic == 'computer-vision' and s.startswith('Prepared by:'):
            continue
        if s.startswith('Steve Nouri'):
            continue
        if topic == 'llm' and (s.startswith('Language Models Interview Handbook') or
                               re.match(r'^— .* — AI Engineering Insider$', s)):
            continue
        if topic == 'docker' and (s == 'Docker Interview Questions' or
                                  re.match(r'^Page \d+ © Copyright', s)):
            continue
        if topic == 'linear-algebra' and re.match(r'^(?:\d+ )?\d+\.\d*\.? [A-Z][A-Z ;,0-9.-]+$', s):
            continue
        if topic == 'probability-statistics' and (
            s.startswith('Compiled by') or re.match(r'^Page \d+ of 71', s)):
            continue
        lines.append(line.rstrip())
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(lines)).strip()


class Document:
    def __init__(self, topic, pages, first_page=1):
        self.starts = []
        parts = []
        offset = 0
        self.first_page = first_page
        for page in pages[first_page - 1:]:
            self.starts.append(offset)
            text = clean_page(page['text'], topic) + '\n'
            parts.append(text)
            offset += len(text)
        self.text = ''.join(parts)

    def page(self, offset):
        return self.first_page + max(0, bisect.bisect_right(self.starts, offset) - 1)


def split_question_answer(block, topic):
    """Prefer explicit answer boundaries; otherwise use a question mark / paragraph."""
    patterns = {
        'aws': r'(?im)^\s*Answer\s*:',
        'computer-vision': r'(?im)^\s*Answer\s*:',
        'llm': r'(?m)^Answer\s*$',
        'nlp': r'(?im)^\s*Answer\s*:',
    }
    match = re.search(patterns.get(topic, r'(?!)'), block)
    if match:
        return block[:match.start()].strip(), block[match.end():].strip(), match.end()
    # Question may wrap over several lines. Blank paragraphs separate unmarked answers.
    mark = re.search(r'\?(?:[ \t]*\n|$)', block)
    if mark:
        end = mark.start() + 1
        # Preserve continuation questions that precede the first blank line.
        if topic == 'data-science':
            blank = re.search(r'\n\s*\n', block)
            if blank and blank.start() > end and '?' in block[end:blank.start()]:
                end = blank.start()
        return block[:end].strip(), block[end:].strip(), end
    blank = re.search(r'\n\s*\n', block)
    if blank:
        return block[:blank.start()].strip(), block[blank.end():].strip(), blank.end()
    lines = block.splitlines(keepends=True)
    end = len(lines[0]) if lines else 0
    return block[:end].strip(), block[end:].strip(), end


def extract_choices(question):
    matches = list(re.finditer(r'(?m)^[ \t]*(?:\d+\.[ \t]*)?(?:\(([a-eA-E])\)|([a-eA-E])[.)])[ \t]+', question))
    if len(matches) < 2:
        return question, []
    labels = [(m.group(1) or m.group(2)).lower() for m in matches]
    # A numbered/lettered proof is not necessarily a multiple-choice question.
    if labels != list('abcde')[:len(labels)]:
        return question, []
    choices = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(question)
        choices.append({'label': labels[i], 'text': question[m.end():end].strip(),
                        'is_correct': None})
    return question[:matches[0].start()].strip(), choices


def record(topic, label, section, question, answer, start, end, raw,
           answer_start=None, answer_end=None, kind='open_ended', notes='', difficulty=None):
    question, choices = extract_choices(question) if kind != 'exercise' else (question, [])
    explanation = None
    if answer and (m := re.search(r'(?im)^Explanation\s*:', answer)):
        answer, explanation = answer[:m.start()].strip(), answer[m.end():].strip()
    # Do not infer correctness for free-form keys or combinations that are ambiguous.
    if choices and answer:
        key = re.match(r'^\(?([a-e])\s*[).]', answer.strip(), flags=re.I)
        multi = re.match(r'^\(?[a-e][).]?\s*(?:and|,|&)\s*\(?[a-e]', answer.strip(), re.I)
        if key and not multi:
            for c in choices:
                c['is_correct'] = c['label'] == key.group(1).lower()
    answer = normalize(answer) if answer else None
    incomplete = bool(answer and re.search(
        r'not (?:too )?sure|see the repo|programming exercise|not (?:yet )?completed|todo', answer, re.I))
    return {
        'source_label': str(label), 'section': section,
        'kind': 'multiple_choice' if choices else kind, 'language': 'en',
        'question': normalize(question), 'choices': choices,
        'answer': answer, 'explanation': explanation,
        'answer_origin': 'pdf' if answer else None,
        'answer_status': ('incomplete' if incomplete else 'source_unverified') if answer else 'missing',
        'page_start': start, 'page_end': end,
        'answer_page_start': answer_start or start if answer else None,
        'answer_page_end': answer_end or end if answer else None,
        'review_status': 'needs_review', 'review_notes': notes,
        'difficulty': difficulty, 'raw_text': normalize(raw),
    }


def parse_numbered(topic, pages):
    first = {'docker': 7, 'llm': 18}.get(topic, 1)
    doc = Document(topic, pages, first)
    if topic in ('computer-vision', 'docker'):
        pattern = r'(?m)^[ \t]*(\d+)\.[ \t]+(?=[A-Z])'
    else:
        pattern = r'(?m)^[ \t]*Q\s*(\d+)\s*[.)]?\s*'
    matches = list(re.finditer(pattern, doc.text))
    if topic == 'docker':
        matches = [m for m in matches if re.search(r'\s{2,}',m.group(0)) or m.group(1)=='9']
    if topic == 'computer-vision':
        # Lists inside explanations are not new interview questions.
        matches = [m for i,m in enumerate(matches) if re.search(r'(?im)^\s*Answer\s*:',
            doc.text[m.end():matches[i+1].start() if i+1<len(matches) else len(doc.text)])]
    result = []
    for i, m in enumerate(matches):
        end = matches[i+1].start() if i + 1 < len(matches) else len(doc.text)
        source_block = doc.text[m.end():end]
        block_start = m.end()+len(source_block)-len(source_block.lstrip())
        block = source_block.strip()
        if topic == 'docker':
            if int(m.group(1)) > 35:
                continue
            # TOC uses nonbreaking spacing; body question titles do too.
            # Exclude numbered lists in answers, whose labels have normal spacing.
            if not re.search(r'\s{2,}', m.group(0)) and int(m.group(1)) != 9:
                continue
        section = ''
        start_page = doc.page(m.start())
        if topic == 'data-science':
            sections = [(1,'Statistics'),(7,'Data Science'),(18,'Data Analysis'),
                        (22,'Machine Learning'),(50,'Deep Learning'),(79,'Miscellaneous'),
                        (106,'Machine Learning — supplementary'),(126,'NLP'),(149,'Computer Vision')]
            section = next(s for p,s in reversed(sections) if start_page >= p)
        elif topic == 'computer-vision':
            prefix = doc.text[:m.start()]
            sections = list(re.finditer(r'(?m)^(OBJECTIVE QUESTIONS|QUESTIONS AND ANSWERS[^\n]*)', prefix))
            section = sections[-1].group(1).strip() if sections else 'OBJECTIVE QUESTIONS'
        elif topic == 'docker':
            n = int(m.group(1))
            section = 'Basic' if n <= 15 else 'Intermediate' if n <= 30 else 'Advanced'
        elif topic == 'llm':
            # Chapter headings precede globally numbered interview questions.
            chapters = list(re.finditer(r'(?m)^Chapter (\d+)\s*\n([\s\S]*?)(?=\nChapter overview\.)',doc.text[:m.start()]))
            section = ('Chapter '+chapters[-1].group(1)+' / '+' '.join(chapters[-1].group(2).split())
                       if chapters else 'Chapter 2 / Tokens, Tokenization, and Context Windows')
        question, answer, split = split_question_answer(block, topic)
        # Trim section dividers / front matter accidentally captured after the last answer.
        if topic == 'computer-vision':
            answer = re.split(r'(?m)^QUESTIONS AND ANSWERS[^\n]*', answer)[0].strip()
        if topic == 'docker':
            answer = re.split(r'(?m)^Docker (?:Basic|Intermediate|Advanced) Interview Questions', answer)[0].strip()
            answer = re.split(r'(?m)^36\.\s+Conclusion', answer)[0].strip()
        if topic == 'llm':
            # Each chapter has roadmaps/diagrams before its first Q: end the previous
            # answer at the next chapter's title (identified from the Contents below).
            answer = trim_llm_tail(answer)
        if not question:
            continue
        if topic == 'data-science' and section == 'Statistics':
            answer = re.split(r'(?m)^Data Science\s*$',answer)[0].strip()
        if topic == 'data-science':
            answer = re.split(r'(?m)^(?:Data Analysis|Machine Learning|Deep Learning|Miscellaneous)\s*$',answer)[0].strip()
        end_offset = m.end() + len(doc.text[m.end():end]) - len(doc.text[m.end():end].lstrip()) + len(block)
        result.append(record(topic, 'Q'+m.group(1), section, question, answer,
                             start_page, doc.page(max(m.start(), end_offset-1)), block,
                             answer_start=doc.page(block_start+split),
                             notes='PDF text extraction; original answer retained without factual verification.',
                             difficulty=section.lower() if topic == 'docker' else None))
    return result


def trim_llm_tail(answer):
    # Detect chapter transition rather than including roadmap/cheatsheet in Q10, Q20, etc.
    return re.split(r'(?m)^(?:\d+\s*\n(?:[A-Z][^\n]*\n)|Chapter\s+\d+\b|References\s*$)', answer)[0].strip()


def parse_rl(pages):
    doc = Document('reinforcement-learning', pages, 5)
    matches = list(re.finditer(r'(?m)^Exercise (\d+\.\d+)[^\n]*', doc.text))
    rows = []
    for i,m in enumerate(matches):
        end = matches[i+1].start() if i+1 < len(matches) else len(doc.text)
        raw = doc.text[m.start():end].strip()
        q = re.search(r'(?m)^Q\s*$', raw)
        a = re.search(r'(?m)^A\s*$', raw)
        if not q:
            continue
        question = raw[q.end():a.start() if a else len(raw)].strip()
        answer = raw[a.end():].strip() if a else None
        rows.append(record('reinforcement-learning', m.group(1), 'Chapter '+m.group(1).split('.')[0],
                           question, answer, doc.page(m.start()), doc.page(max(m.start(),end-1)), raw,
                           answer_start=doc.page(m.start()+a.end()) if a else None, kind='exercise',
                           notes='Mathematical notation/plots require checking the PDF; source solutions are unverified.'))
    return rows


def parse_linear(pages):
    doc = Document('linear-algebra', pages, 9)
    headings = list(re.finditer(
        r'(?m)^(\d+)\.(\d+)\. (Background|Exercises|Problems?|Answers to (?:the )?Odd-Numbered Exercises?)\s*$',
        doc.text, re.I))
    rows, answer_map = [], {}
    for i,h in enumerate(headings):
        end = headings[i+1].start() if i+1 < len(headings) else len(doc.text)
        part = h.group(3).lower()
        if part == 'background':
            continue
        body = doc.text[h.end():end]
        items = list(re.finditer(r'(?m)^\((\d+)\)\s*', body))
        for j,m in enumerate(items):
            finish = items[j+1].start() if j+1 < len(items) else len(body)
            value = body[m.end():finish].strip()
            value = re.split(r'(?m)^CHAPTER \d+|^Part \d+\.|^Bibliography\s*$|^Index\s*$', value)[0].strip()
            start_page = doc.page(h.end()+m.start())
            end_page = doc.page(h.end()+max(m.start(),finish-1))
            key = (h.group(1), m.group(1))
            if part.startswith('answers'):
                answer_map[key] = (value,start_page,end_page)
            else:
                rows.append(record('linear-algebra', f'{h.group(1)}.{part}.{m.group(1)}',
                                   f'Chapter {h.group(1)} / {h.group(3)}', value, None,
                                   start_page,end_page,body[m.start():finish],kind='exercise',
                                   notes='Check matrices, fractions and symbols against PDF. Source only supplies selected exercise answers.'))
    for row in rows:
        chapter,part,n = row['source_label'].split('.')
        if part == 'exercises' and (chapter,n) in answer_map:
            value,start,end = answer_map[chapter,n]
            row.update(answer=normalize(value),answer_origin='pdf',answer_status='source_unverified',
                       answer_page_start=start,answer_page_end=end)
    return rows


def parse_oop(pages):
    # PDF object order differs from visual order. Explicit page/paragraph pairing
    # prevents answers to overriding, diamond problem, etc. shifting to another Q.
    rows = []
    for page_no,page in enumerate(pages,1):
        text = normalize(page['text'])
        matches = list(re.finditer(r'(?m)^Q\s*(\d+)\.\s*([^?]+\?)',text))
        for m in matches:
            n = int(m.group(1))
            rows.append(record('oop','Q'+str(n),'OOP',m.group(2),None,page_no,page_no,text,
                               notes='Answers paired by PDF page and paragraph; source is language-dependent and unverified.'))
    # Answers copied from each source paragraph, including paragraphs preceding Q.
    specs = {
        1:(2,'Object-Oriented Programming','Ans:'),2:(2,'Encapsulation is','Ans:'),
        3:(2,'Inheritance is','Ans:'),4:(3,'Polymorphism allows','Ans:'),
        5:(3,'A constructor is','Ans:'),6:(4,'Method overloading is','Ans:'),
        7:(4,'Method overriding is','Q 6.'),8:(4,'An abstract class is','Ans:'),
        9:(5,'An interface is','Ans:'),10:(5,'A static method','Ans:'),
        11:(6,'A final class','Ans:'),12:(6,'Composition is','Ans:'),
        13:(6,'The super keyword','Ans:'),14:(7,'Method hiding is','Ans:'),
        15:(7,'Constructor chaining','Ans:'),16:(9,'The diamond problem','Q 16.'),
        17:(9,'A shallow copy','Q 17.'),18:(10,'A virtual method','Q 18.'),
        19:(10,'Java achieves','Q 19.'),20:(10,'The final keyword','Q 20.'),
        21:(11,'The SOLID principle','Q 21.'),22:(11,'An abstract class','Q 22.'),
        23:(12,'Encapsulation involves',None),24:(12,'Inheritance creates','Q 24.'),
        25:(12,'In C++, a destructor','Q 25.'),
    }
    for row in rows:
        n = int(row['source_label'][1:])
        p,start,stop = specs[n]
        text = normalize(pages[p-1]['text'])
        begin = text.index(start)
        finish = text.index(stop,begin) if stop else len(text)
        answer = re.sub(r'(?m)^\d{2}\s*$', '', text[begin:finish]).strip()
        row.update(answer=answer,answer_origin='pdf',answer_status='incomplete' if n==21 else 'source_unverified',
                   answer_page_start=p,answer_page_end=p)
        if n==21:row['review_notes'] += ' Source defines SOLID but does not list its five principles.'
    return rows


def parse_probability(pages):
    # Each historical exam has question pages followed by marking memoranda.
    # Native text supplies reliable exam dates; OCR supplies questions/solutions.
    starts = []
    for i,page in enumerate(pages):
        native = page.get('native_text','')
        date = re.search(r'(November|February)\s*[–-]?\s*(20\d\d)',native,re.I)
        if date:
            title=date.group(1).title()+' '+date.group(2)
            if 'exemplar' in native.lower():title='Exemplar / '+title
            starts.append((i,title))
    if not starts:
        raise ValueError('OCR cache must retain native_text to identify examination boundaries')
    rows = []
    for group,(start,date) in enumerate(starts):
        stop = starts[group+1][0] if group+1<len(starts) else len(pages)
        subset = pages[start:stop]
        doc = Document('probability-statistics',subset)
        headers = list(re.finditer(r'(?im)^[ \t]*QUEST[I1][O0]N(?:[ \t]*/[ \t]*VRAAG)?[ \t]*(\d+)\b[^\n]*',doc.text))
        seen = {}
        for i,m in enumerate(headers):
            end = headers[i+1].start() if i+1<len(headers) else len(doc.text)
            raw = doc.text[m.start():end].strip()
            label = m.group(1)
            first_page,last_page = start+doc.page(m.start()),start+doc.page(max(m.start(),end-1))
            if label in seen:
                row = seen[label]
                row.update(answer=(row['answer']+'\n\n' if row['answer'] else '')+raw,
                           answer_origin='pdf',answer_status='source_unverified',
                           answer_page_start=row['answer_page_start'] or first_page,
                           answer_page_end=last_page)
            else:
                row = record('probability-statistics',f'{date} / Question {label}',date,raw,None,
                             first_page,last_page,raw,kind='exercise',
                             notes='OCR draft; verify fractions, Venn diagrams, tables and marking memorandum in PDF. Subquestions kept together with shared context.')
                seen[label]=row
                rows.append(row)
    return rows


def extract(cache, ocr):
    from pypdf import PdfReader
    cache.mkdir(parents=True,exist_ok=True)
    for topic,name,filename in TOPICS:
        pdf = SOURCES_DIR / filename
        digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
        target = cache/(topic+'.json')
        saved = json.loads(target.read_text()) if target.exists() else None
        if saved and saved['sha256']==digest and saved.get('complete',True):
            print('Cached:',filename,flush=True)
            continue
        reader = PdfReader(pdf)
        pages = [{'text':p.extract_text() or '', 'method':'pypdf'} for p in reader.pages]
        if topic == 'probability-statistics':
            if not ocr:
                raise SystemExit('Probability PDF needs OCR: re-run --extract --ocr')
            import pymupdf as fitz
            from rapidocr_onnxruntime import RapidOCR
            import numpy as np
            import cv2
            cv2.setNumThreads(1)
            engine = RapidOCR(intra_op_num_threads=2, inter_op_num_threads=1)
            document = fitz.open(pdf)
            if saved and saved['sha256']==digest:
                pages=saved['pages']
            for i,page in enumerate(document):
                if pages[i]['method']=='rapidocr':continue
                # Original embedded scan is sharper and cheaper than rerendering it.
                scans=[x for x in reader.pages[i].images if x.image.width>250 and x.image.height>100]
                if len(scans)==1:
                    scan=scans[0]
                    pixels=np.array(scan.image.convert('RGB'))
                else:
                    pix = page.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
                    pixels = np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)
                results,_ = engine(pixels,use_cls=False)
                lines = results or []
                pages[i] = {'text':'\n'.join(x[1] for x in lines),'method':'rapidocr',
                            'native_text':pages[i]['text'],
                            'ocr_lines':[{'box':x[0],'text':x[1],'confidence':float(x[2])} for x in lines]}
                print(f'OCR {filename}: {i+1}/{len(document)}',flush=True)
                # Checkpoint each page so interrupted OCR can resume safely.
                write_json(target,{'sha256':digest,'complete':False,'pages':pages})
            document.close()
        write_json(target,{'sha256':digest,'complete':True,'pages':pages})
        print('Extracted:',filename,len(pages),'pages',flush=True)


def build(cache):
    all_topics,all_sources,all_questions,all_pages = [],[],[],[]
    overrides = json.loads(OVERRIDES_PATH.read_text(encoding='utf-8'))
    used_overrides = set()
    for topic,name,filename in TOPICS:
        data = json.loads((cache/(topic+'.json')).read_text(encoding='utf-8'))
        if not data.get('complete',True):
            raise ValueError(f'Incomplete extraction: {filename}; resume with --extract --ocr')
        pages = data['pages']
        pdf = SOURCES_DIR / filename
        digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
        if digest != data['sha256']:
            raise ValueError(f'Source changed: {filename}; extract it again')
        parser = {'reinforcement-learning':parse_rl,'linear-algebra':parse_linear,
                  'oop':parse_oop,'probability-statistics':parse_probability}.get(topic)
        rows = parser(pages) if parser else parse_numbered(topic,pages)
        source = {'id':topic+'-pdf','topic_id':topic,'path':pdf.relative_to(PROJECT_DIR).as_posix(),
                  'sha256':digest,'page_count':len(pages),
                  'extraction_method':'+'.join(sorted({p['method'] for p in pages}))}
        all_topics.append({'id':topic,'name':name,'collection_year':COLLECTION_YEAR})
        all_sources.append(source)
        for i,row in enumerate(rows,1):
            row.update(id=f'{topic}-{i:04d}',topic_id=topic,source_id=source['id'],ordinal=i)
            if row['id'] in overrides:
                changes=overrides[row['id']]
                allowed={'question','answer','answer_origin','answer_status','explanation',
                         'review_status','review_notes','difficulty','choices',
                         'answer_page_start','answer_page_end'}
                if set(changes)-allowed:
                    raise ValueError('Unsupported override fields: '+str(set(changes)-allowed))
                if 'answer' in changes:
                    row['source_answer']=row['answer']
                    row['answer_origin']='editorial'
                    row['answer_status']='source_unverified' if changes['answer'] else 'missing'
                row.update(changes)
                if 'answer' in changes and not changes['answer']:
                    row.pop('source_answer',None)
                    row.update(answer=None,explanation=None,answer_origin=None,
                               answer_status='missing',answer_page_start=None,
                               answer_page_end=None,raw_text=row['question'])
                    for choice in row['choices']:
                        choice['is_correct']=None
                if row['answer'] and row['answer_page_start'] is None:
                    row['answer_page_start']=row['page_start']
                    row['answer_page_end']=row['page_end']
                used_overrides.add(row['id'])
            row['content_hash']=hashlib.sha256(re.sub(r'\s+',' ',row['question']).lower().encode()).hexdigest()
        write_json(QUESTIONS_DIR/f'{topic}.json', {'schema_version':1,'topic':all_topics[-1],
                                              'source':source,'questions':rows})
        all_questions.extend(rows)
        all_pages.extend((source['id'],i+1,p['text'],p['method']) for i,p in enumerate(pages))

    if set(overrides)-used_overrides:
        raise ValueError('Unknown question IDs in overrides: '+str(set(overrides)-used_overrides))

    DATABASE_PATH.parent.mkdir(parents=True,exist_ok=True)
    temp = DATABASE_PATH.with_name(DATABASE_PATH.name+'.tmp')
    if temp.exists():temp.unlink()
    db = sqlite3.connect(temp)
    db.executescript(SCHEMA_PATH.read_text())
    db.executemany('INSERT INTO metadata VALUES (?,?)', [('schema_version','1'),('collection_year',str(COLLECTION_YEAR)),
        ('answer_policy','Source answers are unverified; missing solutions are not invented.')])
    db.executemany('INSERT INTO topics VALUES (:id,:name,:collection_year)',all_topics)
    db.executemany('INSERT INTO sources VALUES (:id,:topic_id,:path,:sha256,:page_count,:extraction_method)',all_sources)
    db.executemany('INSERT INTO source_pages VALUES (?,?,?,?)',all_pages)
    db.executemany('''INSERT INTO questions VALUES
        (:id,:topic_id,:source_id,:source_label,:section,:ordinal,:kind,:language,:question,
         :page_start,:page_end,:raw_text,:content_hash,:review_status,:review_notes,:difficulty)''',all_questions)
    for q in all_questions:
        if q['answer']:
            db.execute('INSERT INTO answers VALUES (?,?,?,?,?,?,?,?)',
                (q['id'],q['answer'],q['answer_origin'],q['answer_status'],q['answer_page_start'],
                 q['answer_page_end'],q['explanation'],q['review_notes']))
        db.executemany('INSERT INTO choices VALUES (?,?,?,?)',
                       [(q['id'],c['label'],c['text'],c['is_correct']) for c in q['choices']])
        db.execute('INSERT INTO question_search VALUES (?,?,?,?)',
                   (q['id'],q['topic_id'],q['question'],(q['answer'] or '')+'\n'+(q['explanation'] or '')))
    db.commit()
    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    assert not db.execute('PRAGMA foreign_key_check').fetchall()
    db.close()
    temp.replace(DATABASE_PATH)
    report = {'schema_version':1,'collection_year':COLLECTION_YEAR,'topics':len(all_topics),
              'sources':len(all_sources),'pages':len(all_pages),'questions':len(all_questions),
              'duplicate_content_groups':sum(n>1 for n in Counter(q['content_hash'] for q in all_questions).values()),
              'answer_status':dict(Counter(q['answer_status'] for q in all_questions)),
              'by_topic':[{**t,'question_count':sum(q['topic_id']==t['id'] for q in all_questions),
                           'answer_status':dict(Counter(q['answer_status'] for q in all_questions if q['topic_id']==t['id']))}
                          for t in all_topics]}
    write_json(REPORT_PATH,report)
    write_json(QUESTIONS_DIR/'index.json',{'schema_version':1,'collection_year':COLLECTION_YEAR,
        'topics':[{**t,'file':t['id']+'.json','question_count':r['question_count']}
                  for t,r in zip(all_topics,report['by_topic'])]})
    print(json.dumps(report,ensure_ascii=False,indent=2))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extract',action='store_true')
    parser.add_argument('--ocr',action='store_true')
    parser.add_argument('--cache',type=Path,default=EXTRACTED_DIR)
    args=parser.parse_args()
    if args.extract:extract(args.cache,args.ocr)
    build(args.cache)


if __name__=='__main__':main()
