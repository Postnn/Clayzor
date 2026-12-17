// node replay_v2.cjs <Kesco.App.Web.Themes> <Styles> <Clayzor.Lib.Web.Controls>
const path=require('node:path')
const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict')
function read(path,sha){
 const bytes=fs.readFileSync(path)
 const s=['utf-8','windows-1251'].map(enc=>new TextDecoder(enc).decode(bytes).replace(/\r\n/g,'\n'))
  .find(txt=>crypto.createHash('sha256').update(txt).digest('hex')===sha)
 assert.ok(s,'Сверьте ревизию и строки исходника')

 return (a,b)=>s.split('\n').slice(a-1,b).join('\n')
}
const sel=read(path.join(process.argv[2],'Kesco.Lib.Web.DataObjectModel/Web/Resources/Select.js'),'2faa3acaf51f915bb72b59d73a7b8655170740003523969df4fe6e18c0e7aef3')
const flag=read(path.join(process.argv[2],'Kesco.Lib.Web.DataObjectModel/Web/Resources/CheckBox.js'),'34f5f20b71c3d23c279339be14e96fdbb650d040a484d3b94d85ec5c66cc3628')
const search=read(path.join(process.argv[2],'Themes/search.aspx'),'2285f7c3845bfe839c2a0cef1f78e88f3cd2c7fac3ff1628c8452bcdc1fdc6da')
const dlg=read(path.join(process.argv[3],'js/Kesco.Dialog.js'),'13faca058a705564250d2001b5e9df463de2c9adac5b02645edbc6e21d415fa8')
const v4=read(path.join(process.argv[3],'js/Kesco.V4.js'),'be468e872ab20c74c45ac5fbab9e996bfd095d0fdb8c508cd75ccd41724609c3')
const cs=read(path.join(process.argv[4],'wwwroot/js/claySelectAdvancedSearch.js'),'0779f111f4ba71391f5e38f09f1a3cb61be74d9f0eecb460f2314359ba162cd1')
const js=read(path.join(process.argv[3],'script.js'),'e6eaeb5be72c51785a9f08bac64463b50898dae3feccb0f3cf5d21b9021f20e1')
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

async function main(){
 const calls=[],attrs={value:'0',text:'Все',flags:0},input={value:'Все',style:{},getAttribute:()=>null}
 const els={xInp:input,xBtn:{style:{}},xBtnDetails:{style:{}}}
 const box=vm.createContext({event:{},document:{all:id=>els[id],popup:{isOpen:false}},
  getControlElement:()=>({getAttribute:k=>attrs[k],setAttribute:(k,v)=>attrs[k]=v}),
  frmXml:{documentElement:{setAttribute(){}}},doSrvCmd:(...a)=>calls.push(a),doSrvCmdAsync:(...a)=>calls.push(a)})
 vm.runInContext(sel(10,120)+'\n'+flag(1,28),box,{timeout:1000})
 box.select_refresh_buttons('x')
 check('legacy details for wildcard',els.xBtnDetails.style.display,'block')
 input.value='Новая'
 box.select_refresh_buttons('x')
 check('unresolved text',els.xBtnDetails.style.display,'none')
 box.event.keyCode=27;box.select_onkeydown('x')
 check('Esc restores without search',[input.value,calls.length],['Все',0])
 box.event.keyCode=13;box.select_onkeydown('x')
 check('Enter on accepted text changes to Tab',box.event.keyCode,9)
 input.value='12';box.event.keyCode=13;box.select_onkeydown('x')
 check('Enter on typed text',calls.pop(),['V3EV_Control','x','TextChanged','12'])
 box.event.toElement={id:'xBtn'};box.select_onbeforedeactivate('x')
 check('blur into own button',calls.length,0)
 box.event.toElement={id:'outside'};input.value='';box.select_onbeforedeactivate('x')
 check('empty blur',calls.pop(),['V3EV_Control','x','TextChanged',''])
 input.src='?_rc=icon&src=CheckBoxEnabledUnchecked.gif'
 box.flag_onclick('x');check('local flag',[attrs.value,calls.length],['1',0])
 box.event.keyCode=13;box.flag_onkeypress('x');check('Enter on flag sends, no toggle',[attrs.value,calls.pop()],['1',['V3EV_Control','x','Changed']])
 attrs.flags=4096;box.flag_onclick('x');check('notifying flag',[attrs.value,calls.pop()],['0',['V3EV_Control','x','Changed']])
 const init=vm.createContext({kescoParams_getP:()=>({getAttribute:()=>null})})
 vm.runInContext(js(469,506)+'\n'+search(66,92),init,{timeout:1000})
 let failure='';try{init.init()}catch(e){failure=e.name}
 check('init without return and default',failure,'TypeError')
 for (const mode of [2,4]){
  const h=run(mode);h.click(h.a,h.z)
  h.p.a.checked=true;h.p.a.imageurl='Ok.gif';h.ctx.kescoTree_selectedID+='\x1e11\x1fT11'
  h.click(h.p);check('ambiguous uncheck parent '+mode,h.ids(),[21])
 }
 const commands=[],jq={isArray:Array.isArray,v4_windowManager:{openPopupWindow:(url,cxt,cb)=>jq.cb=cb}}
 const ctx=vm.createContext({$:jq,cmd:(...a)=>commands.push(a)})
 vm.runInContext('var mgr={'+dlg(17,26)+'}\n'+v4(640,643)+'\n'+v4(1575,1598),ctx,{timeout:1000})
 ctx.mgr.selectEntity('mock','C','K',ctx.v4s_setSelectedValue,'True')
 jq.cb(null);jq.cb('12');check('proxy ignores non-arrays',commands.length,0)
 jq.cb([]);check('proxy empty sends clear only',commands.splice(0),[['ctrl','C','cmd','clearSelectedItems']])
 const items=[{value:'12',label:'Один'},{value:'13',label:'Два'}]
 jq.cb(items);check('proxy multiple emits separate IDs',commands.splice(0),[['ctrl','C','cmd','clearSelectedItems'],['ctrl','C','vn','12','tn','Один','next',1],['ctrl','C','vn','13','tn','Два','next',1]])
 ctx.v4s_setSelectedFullValue('C','K',items,'True')
 check('different handler emits one JSON',commands.splice(0).map(a=>a[3]),['clearSelectedItems',JSON.stringify(items)])
 const id='a'.repeat(32),origin='https://parent.invalid',acks=[]
 let handler,timeout,closed=0
 const opener={location:{origin},postMessage:(data,target)=>acks.push({data,target})}
 const window={opener,location:new URL('https://child.invalid/?return=2&returnAck=1&requestId='+id+'&returnOrigin='+origin),
  addEventListener:(t,f)=>handler=f,removeEventListener:()=>handler=null,setTimeout:f=>{timeout=f;return 1},clearTimeout(){},close:()=>closed++}
 const c=vm.createContext({window,URLSearchParams,URL,crypto:require('node:crypto').webcrypto})
 vm.runInContext(cs(1,10000),c,{timeout:1000})
 const send=v=>window.claySelectAdvancedSearch.returnValue(id,v)
 function ack(decision,i,source=opener){const {requestId,revision,receipt}=acks[i].data;handler({source,origin,data:{type:'clay-select-ack',requestId,revision,receipt,decision}})}
 check('reject scalar in multiple',send(12),false)
 let sent=send([]);ack('Accepted',0,{});check('wrong source ignored',closed,0)
 timeout();check('no ACK',await sent,false)
 check('timeout freezes value',send([12]),false)
 sent=send([]);ack('Accepted',0);check('discard old receipt',[closed,acks[1].data.revision],[0,1])
 ack('Rejected',1);check('rejection keeps open',[await sent,closed],[false,0])
 sent=send([12]);ack('Accepted',2);check('changed result only after rejection',[await sent,closed,acks[2].data.revision,acks[2].target],[true,1,2,origin])
 console.log('PASS',n,'observations. Mocked V3, tree, V4, ClaySelect. No browser, DB or .NET.')
}
main().catch(e=>{console.error(e);process.exitCode=1})
