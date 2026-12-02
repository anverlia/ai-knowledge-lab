const L='2025-11-25', M='2026-07-28';
// id, client revs, abstract stdio probe, server revs, result, listed, permitted, extension wanted, both support, expected
const cases=[
['modern',[M],'modern',[M],{resultType:'complete'},1,1,0,0,'read-ok'],
['legacy-dual',[M,L],'legacy',[L],{},1,1,0,0,'read-ok'],
['legacy-modern-only',[M],'legacy',[L],{},1,1,0,0,'no-compatible-version'],
['modern-error-no-match',[M,L],'unsupported',['2099-01-01',L],{},1,1,0,0,'no-compatible-version'],
['extension-not-shared',[M],'modern',[M],{resultType:'complete'},1,1,1,0,'extension-unavailable'],
['extension-shared',[M],'modern',[M],{resultType:'complete'},1,1,1,1,'read-ok'],
['listed-not-permitted',[M],'modern',[M],{resultType:'complete'},1,0,0,0,'not-permitted'],
['tool-not-listed',[M],'modern',[M],{resultType:'complete'},0,1,0,0,'not-listed'],
['modern-missing-result-type',[M],'modern',[M],{},1,1,0,0,'invalid-result'],
['input-is-not-final',[M],'modern',[M],{resultType:'input_required'},1,1,0,0,'needs-input'],
['tool-error-is-not-success',[M],'modern',[M],{resultType:'complete',isError:true},1,1,0,0,'tool-error']];
function checked(c){const [,client,probe,server,result,listed,permitted,wants,both]=c; const rev=client.find(v=>server.includes(v)&&(probe==='legacy'?v===L:v!==L));if(!rev)return 'no-compatible-version';if(wants&&(rev===L||!both))return 'extension-unavailable';if(!listed)return 'not-listed';if(!permitted)return 'not-permitted';const type=result.resultType??(rev===L?'complete':null);if(type==='input_required')return 'needs-input';if(type!=='complete')return 'invalid-result';return result.isError?'tool-error':'read-ok';}
function naive(c){return !c[5]?'not-listed':c[4].isError?'tool-error':'read-ok';}
const rows=cases.map(c=>({id:c[0],expected:c[9],checked:checked(c),naive:naive(c)}));const out={total:rows.length,checked:rows.filter(r=>r.checked===r.expected).length,naive:rows.filter(r=>r.naive===r.expected).length,rows};if(out.checked!==11||out.naive!==5)throw Error('regression');console.log(JSON.stringify(out,null,2));
