#!/usr/bin/env python3
"""Read-only search and sampling; no external dependencies."""
import argparse
import json
import sqlite3
from paths import DATABASE_PATH


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--topic', help='Topic ID, e.g. nlp, docker, llm')
    parser.add_argument('--search', help='Plain text search (FTS5 terms)')
    parser.add_argument('--limit',type=int,default=10)
    parser.add_argument('--sample',action='store_true',help='Random practice selection')
    parser.add_argument('--answered-only',action='store_true')
    parser.add_argument('--ready-only',action='store_true',help='Reviewed question + verified answer only')
    parser.add_argument('--topics',action='store_true')
    args = parser.parse_args()
    if not 1 <= args.limit <= 1000:
        parser.error('--limit must be between 1 and 1000')
    if args.search is not None and not args.search.strip():
        parser.error('--search must contain at least one term')
    path=DATABASE_PATH
    db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    db.row_factory=sqlite3.Row
    if args.topics:
        rows=db.execute('''SELECT t.id,t.name,COUNT(q.id) AS questions,
                 COUNT(a.question_id) AS answers FROM topics t
                 LEFT JOIN questions q ON q.topic_id=t.id
                 LEFT JOIN answers a ON a.question_id=q.id GROUP BY t.id ORDER BY t.id''').fetchall()
    else:
        where,params=[],[]
        if args.topic:
            where.append('topic_id=?');params.append(args.topic)
        if args.search:
            # Quote each token so user input cannot inject FTS syntax/operators.
            terms=['"'+s.replace('"','""')+'"' for s in args.search.split()]
            where.append('id IN (SELECT question_id FROM question_search WHERE question_search MATCH ?)')
            params.append(' AND '.join(terms))
        if args.answered_only:where.append('answer IS NOT NULL')
        if args.ready_only:where.append('ready_for_assessment=1')
        sql='SELECT * FROM question_bank'+(' WHERE '+' AND '.join(where) if where else '')
        sql+=' ORDER BY '+('random()' if args.sample else 'topic_id,ordinal')+' LIMIT ?'
        rows=db.execute(sql,[*params,args.limit]).fetchall()
    result=[]
    for row in rows:
        item=dict(row)
        if not args.topics:
            item['choices']=[dict(c) for c in db.execute(
                'SELECT label,text,is_correct FROM choices WHERE question_id=? ORDER BY label',(item['id'],))]
            item['source_link']='../'+item['source_path'].removeprefix('interview/')+'#page='+str(item['page_start'])
        result.append(item)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    db.close()


if __name__=='__main__':main()
