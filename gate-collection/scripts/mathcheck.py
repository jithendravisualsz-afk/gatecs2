"""Check archive math expressions against the installed GATEOS KaTeX parser, read-only."""
from audit import *
import subprocess
def main():
    a=json.loads((TMP/'questions.json').read_text())
    expressions=[]
    for q in a:
        for field,value in [('stem',q['question_text']),*[(f'option{i+1}',o) for i,o in enumerate(q['options'] or [])]]:
            for i,m in enumerate(re.finditer(r'\[latex\]([\s\S]*?)\[/latex\]',value,re.I)):
                expressions.append([q['id'],field,i,m[1]])
    code="""const fs=require('fs'),k=require('katex');const all=JSON.parse(fs.readFileSync(0,'utf8'));
const bad=[];for(const [id,field,i,tex] of all){try{k.renderToString(tex,{throwOnError:true,strict:'ignore'})}
catch(e){bad.push({id,field,expression:i,issue:'KaTeX parse failure; inspect original',offset:e.position??null})}}console.log(JSON.stringify(bad))"""
    result=subprocess.run(['node','-e',code],cwd=ROOT.parent/'GATECS',input=json.dumps(expressions),capture_output=True,text=True,check=True)
    bad=json.loads(result.stdout)
    dump(REPORT/'math-review.json',dict(expressions_checked=len(expressions),failures=len(bad),affected_records=len({x['id'] for x in bad}),records=bad))
if __name__=='__main__':main()
