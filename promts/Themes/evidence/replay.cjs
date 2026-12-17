// node replay.cjs <Styles/script.js> <Themes/addUser.aspx>
// Выполняются только фрагменты двух проверенных файлов, без сетевых обращений.
const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict')
function read(path,sha){
 const bytes=fs.readFileSync(path)
 const s=['utf-8','windows-1251'].map(enc=>new TextDecoder(enc).decode(bytes).replace(/\r\n/g,'\n'))
  .find(txt=>crypto.createHash('sha256').update(txt).digest('hex')===sha)
 assert.ok(s,'Сверьте ревизию и строки исходника')

 return (a,b)=>s.split('\n').slice(a-1,b).join('\n')
}
const js=read(process.argv[2],'e6eaeb5be72c51785a9f08bac64463b50898dae3feccb0f3cf5d21b9021f20e1')
const add=read(process.argv[3],'f94366d45267502ea8cd6389b5587db2bbd9717bad8d49acade50013989f78fc')
let n=0
function check(name,actual,expected){
 let value=JSON.parse(JSON.stringify(actual))
 assert.deepEqual(value,expected,name)
 console.log(++n,name,JSON.stringify(value))
}
function run(mode,mvc=null){
 const params={return:String(mode),mvc}
 const ctx=vm.createContext({event:{srcElement:{clickedNodeIndex:0}},delGif:'Delete.gif',okGif:'Ok.gif',
  cNodesFromQString:'',cExpNodesServer:'',_treeTemplateName:'ThemeTreeTemplate',
  kescoParams_get:k=>params[k]==null?null:[false,true,params[k]],kescoParams_set:(k,v)=>params[k]=v,
  DialogPageReturn:(v,p)=>ctx.out=[v,p],returnMvcDialogResult:(v,e)=>ctx.out=[v,e],
  DialogPageOpen:url=>ctx.opened=url,tView:{getTreeNode:()=>ctx.current}})
 vm.runInContext([js(3184,3188),js(4259,4470),js(4494,4577)].join('\n'),ctx,{timeout:1000})
 function node(id,parent=null,text='T'+id){
  const a={id:String(id),text,checked:false,imageurl:''},children=[]
  const o={a,getChildren:()=>children,getParent:()=>parent,getAttribute:k=>a[k.toLowerCase()],
   findAttribute:k=>a[k.toLowerCase()],setAttribute:(k,v)=>a[k.toLowerCase()]=v}
  if(parent)parent.getChildren().push(o)
  return o
 }
 const root=node(0),p=node(11,root),a=node(12,p),b=node(13,p),z=node(21,root)
 return {ctx,params,root,p,a,b,z,click:(...nodes)=>nodes.forEach(x=>{ctx.current=x;ctx.kescoTree_CheckBoxClick()}),
 ids:()=>ctx.kescoTree_selectedID.split('\x1e').filter(Boolean).map(s=>+s.split('\x1f')[0])}
}
for(const mode of [2,3,4]){
 const h=run(mode)
 h.click(h.a,h.b,h.z)
 check('siblings '+mode,h.ids(),[12,13,21])
 h.click(h.p)
 check('parent '+mode,h.ids(),mode===3?[12,13,21,11]:[21,11])
 h.click(h.a)
 check('child '+mode,h.ids(),mode===3?[13,21,11]:[21,12])
}
{
 const h=run(2);h.click(h.a,h.root);check('catalog root',h.ids(),[0])
 h.click(h.b);check('leaf after root',h.ids(),[13])
 h.params.ThemeTreeTemplate='120,13';h.ctx.current=h.a;h.ctx.kescoTree_Expand(false)
 check('collapse 12 in 120,13 (legacy defect)',h.params.ThemeTreeTemplate,'0,13')
}
{
 const h=run(1,'4');h.a.a.text='  Текст  ';h.click(h.a)
 check('single even with mvc',h.ctx.out,['12\x1fТекст',0])
 h.ctx.kescoTree_NodeClick();check('separate handler only',h.ctx.opened,'UsersbyTheme.aspx?clid=12&id=12&title=Текст')
}
{
 const h=run(2);h.ctx.kescoTree_Save();check('legacy empty',h.ctx.out,['-1\x1f',0])
 h.click(h.a,h.b);h.ctx.kescoTree_Save();check('legacy multiple',h.ctx.out,['12\x1fT12\x1e13\x1fT13',0])
}
for(const mode of ['1','4']){
 const h=run(2,mode);h.ctx.kescoTree_Save();check('mvc empty '+mode,h.ctx.out,[[],true])
 h.click(h.a);h.ctx.kescoTree_Save();check('mvc '+mode,h.ctx.out,[[{value:'12',label:'T12'}],true])
}
{
 const h=run(2);h.a.a.text='A (B)';h.click(h.a,h.a)
 check('regex caption (legacy defect)',h.ids(),[12,12])
}
{
 const rows=['7','9'].map(id=>({firstChild:{firstChild:{checked:true,id}}}))
 rows[0].nextSibling=rows[1];const body={firstChild:rows[0]}
 const ctx=vm.createContext({event:{srcElement:{type:'checkbox',checked:true}},alert:()=>{}})
 vm.runInContext(add(26,65),ctx,{timeout:1000})
 check('initial ch despite rendered checks',ctx.ch,'')
 ctx.event.srcElement.parentElement={parentElement:{parentElement:body}}
 ctx.selectCatalog();check('all enumerated',ctx.ch,'7;9')
 ctx.event.srcElement.parentElement={parentElement:{parentElement:{nextSibling:body}}}
 ctx.doAll();check('all incl future',ctx.ch,'0')
}
console.log('PASS',n,'observations. Mocked tree, DOM, transport. No IE, DB or Clayzor.')
