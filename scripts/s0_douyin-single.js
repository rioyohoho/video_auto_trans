/**
// GET VIDEO ID
let x = (t="")=> t?t.slice(t.lastIndexOf('/')+1,t.length):t
let loadNotic = txt => notify.showNotification(txt, {type:"info",loading:true,sticky:true})
let data = undefined, interval = 1.5e3
let cls = Number($('[data-e2e="user-tab-count"]').innerText)
let ls = $('[data-e2e="scroll-list"]')
let noticID =  loadNotic(`Đang tải danh sách người dùng... ${ls.children.length}/${cls}`)
let getList = setInterval(_ => {
    if(ls.children.length  == cls) {
        data = Array.from(ls.children).map(e => x(e.querySelector('a[href]').href))
        notify.hideNotification(noticID)
        notify.notifyAction(`Đã tải xong (${data.length}) danh sách người dùng!`, "success", 3e3)
        clearInterval(getList)
    } else if (noticID) {
        if (ls.children.length < 1) $('[data-e2e="user-post-list"]>div span')?.click()
        notify.hideNotification(noticID)
        noticID = loadNotic(`Đang tải danh sách người dùng... ${ls.children.length}/${cls}`)
    }
    ls.scrollIntoView(false)
}, interval)


// https://www.douyin.com/video/[aweme_id]
let findValueInObject = (n,e,t=4) =>{const r=String(e),o=new WeakSet,i=[];function f(n,e,a){if(null==n||a>t)return;if("string"==typeof n||"number"==typeof n||"bigint"==typeof n)return void(String(n)===r&&i.push({path:e,value:n}));if("object"!=typeof n)return;if(o.has(n))return;if(o.add(n),n instanceof Node||n===window||n===document)return;const c=Array.isArray(n)?n.entries():Object.entries(n);for(const[t,r]of c){if(i.length>=30)break;f(r,Array.isArray(n)?`${e}[${t}]`:`${e}.${t}`,a+1)}}for(const n of Object.getOwnPropertyNames(window)){if(i.length>=30)break;try{f(window[n],`window.${n}`,1)}catch(n){}}return i}
let y = (t="")=> t?t.slice(t.lastIndexOf('/')+1,t.length):t
// console.log(findValueInObject(window,y(this.location.pathname),4));
*/



let cre=(e,t={},...n)=>{const tp=window.trustedTypes?(window.trustedTypes.createPolicy("cre_policy",{createHTML:s=>s})||null):null,asHTML=s=>tp?tp.createHTML(s):s;let i=document.createElement(e);if(t&&"object"==typeof t){let{_attrs:r={},_evts:c={},innerHTML:h,...s}=t;Object.assign(i,s),void 0!==h&&(i.innerHTML=asHTML(String(h))),Object.keys(r).forEach(k=>{i.setAttribute(k,r[k])}),Object.keys(c).forEach(evt=>{"function"==typeof c[evt]&&i.addEventListener(evt,c[evt])})}return n.forEach(c=>{"string"==typeof c?(c.includes("<")&&c.includes(">")?i.insertAdjacentHTML("beforeend",asHTML(c)):i.append(document.createTextNode(c))):c instanceof Element&&i.append(c)}),i};
let notify=(e=>{
    let r=cre("div",{_attrs:{id:"notify_"+Math.random().toString(36).substring(3,6)},style:"position:fixed;bottom:.5em;right:0;transform:translate(-.5em);z-index:9999;display:flex;flex-direction:column;gap:0.1em;"});const mount=()=>{if(document.body&&!r.isConnected)document.body.prepend(r)};if(document.body)mount();else document.addEventListener("DOMContentLoaded",mount,{once:true});if(!document.getElementById("notify-spin-style")){let i=document.createElement("style");i.id="notify-spin-style",i.textContent="@keyframes notify-spinner-border {to { transform:rotate(360deg);}}",(document.head||document.documentElement).appendChild(i)}
    let n={type:e,container:r,notificationIdCounter:0,confirm(t,...r){mount();let i=r.length>0?r:[["Cancel","warning"],["OK","primary"]],n=e.info;return new Promise(o=>{let done=false,s=t=>{if(done)return;done=true,l.remove(),document.removeEventListener("keydown",a),o(t)},c=i.map((t,o)=>{let[n,i]=t,a=e[i]||e.primary;return cre("button",{textContent:n,style:`padding:10px 20px;background-color:${a.border};color:${"#FFFFFF"===a.text?"white":a.text};border:none;cursor:pointer;font-size:16px;transition:background-color .2s;flex-grow:1;`,_evts:{click:()=>s(o)}})}),d=cre("div",{style:"display:flex;justify-content:center;gap:15px;"},...c),p=cre("div",{_evts:{click:t=>t.stopPropagation()},style:`padding:25px;max-width:400px;width:90%;background-color:${n.bg};color:${n.text};border:.5px solid ${n.border};box-shadow:0 4px 12px rgba(0,0,0,.3);cursor:default;display:flex;flex-direction:column;`},cre("p",{textContent:t,style:`margin-bottom:20px;font-weight:bold;text-align:center;color:${n.text};font-size:18px;`}),d),l=cre("div",{tabIndex:-1,style:"font-family:sans-serif;position:fixed;top:0;left:0;width:100vw;height:100vh;background-color:rgba(0,0,0,.8);display:flex;justify-content:center;align-items:center;z-index:1100;cursor:pointer;",_evts:{click:()=>s(-1)}},p);document.body.prepend(l),l.focus();let a=t=>{if("Escape"===t.key)t.preventDefault(),s(0);else if("Enter"===t.key)t.preventDefault(),s(1);else/^[0-9]$/.test(t.key)&&(t.preventDefault(),s(Number(t.key)))};document.addEventListener("keydown",a)})},input(t,r="info"){mount();let i=e[r]||e.info;return new Promise(r=>{let done=false,n=t=>{if(done)return;done=true,s.remove(),r(t)},d=cre("textarea",{_attrs:{placeholder:new DOMParser().parseFromString(t,'text/html')?.body.textContent||'',rows:"4"},style:`background:transparent;width:100%;padding:10px;margin-bottom:15px;box-sizing:border-box;border:.5px solid ${i.border};resize:vertical;font-size:16px;outline:none;transition:border-color 0.3s;`,_evts:{keydown(t){"Enter"!==t.key||t.shiftKey||(t.preventDefault(),n(d.value))}}}),a=cre("div",{_evts:{click:t=>t.stopPropagation()},style:`padding:25px;max-width:500px;width:90%;background-color:${i.bg};color:${i.text};border:.5px solid ${i.border};box-shadow:0 4px 12px rgba(0, 0, 0, 0.3);cursor:default;display:flex;flex-direction:column;`},cre("p",{innerHTML:t,style:`margin-bottom:15px;font-weight:bold;text-align:center;color:${i.text};`}),d,cre("div",{style:"display:flex;justify-content:flex-end;gap:10px;"},cre("button",{textContent:"Hủy",style:"padding:8px 15px;background-color:#ccc;color:#333;border:none;cursor:pointer;font-size:16px;transition:background-color 0.2s;",_evts:{click:()=>n(null)}}),cre("button",{textContent:"Gửi",style:`padding:8px 15px;background-color:${e.primary.bg};color:${e.primary.text};border:none;cursor:pointer;font-size:16px;transition:background-color 0.2s;`,_evts:{click:()=>n(d.value)}}))),s=cre("div",{style:"font-family:sans-serif;position:fixed;top:0px;left:0px;width:100vw;height:100vh;background-color:rgba(0, 0, 0, 0.8);display:flex;justify-content:center;align-items:center;z-index:1100;cursor:pointer;",_evts:{click:()=>n(null)}},a);document.body.prepend(s),d.focus()})},showNotification(t,i={}){mount();let n="notification-"+ ++this.notificationIdCounter,d=e[i.type||"info"]||e.info,a=[];if(i.loading){let s=cre("div",{_attrs:{role:"status"},style:"display:inline-block;width:1rem;height:1rem;vertical-align:-0.125em;border:0.15em solid currentColor;border-right-color:transparent;border-radius:50%;animation:notify-spinner-border 0.75s linear infinite;margin-right:0.5rem;"});a.push(s)}let l=cre("div",{innerHTML:t});a.push(l);let c=cre("div",{_attrs:{id:n},style:`min-width:300px;max-width:90vw;padding:10px 20px;border:1px solid ${d.border};display:flex;align-items:center;box-shadow:0 0.5rem 1rem rgba(0, 0, 0, 0.15);color:${d.text};background-color:${d.bg};`},...a);return r.appendChild(c),i.sticky||i.loading||setTimeout(()=>this.hideNotification(n),i.duration||3e3),n},hideNotification(t){let e=document.getElementById(t);e&&(e.style.transition="opacity 0.5s ease",e.style.opacity=0,setTimeout(()=>e.remove(),500))},notifyAction(t,e="info",o=3e3){return n.showNotification(t,{type:e,duration:o})},async notifyPromise(t,e){let o=n.showNotification(t,{type:"primary",loading:!0,sticky:!0});try{let res=await e;return n.hideNotification(o),n.showNotification(`${t} thành công!`,{type:"success"}),res}catch(r){throw n.hideNotification(o),n.showNotification(`${t} thất bại!`,{type:"danger"}),console.error("Promise failed:",r),r}}};
    return n
})({
    info:{text:"#04566A",bg:"#DFF6FF",border:"#4A90E2"},
    primary:{text:"#FFFFFF",bg:"#007BFF",border:"#004B8D"},
    success:{text:"#155724",bg:"#D4EDDA",border:"#398B4B"},
    warning:{text:"#856404",bg:"#FFF3CD",border:"#D9B300"},
    danger:{text:"#850404ff",bg:"#ffcdcd",border:"#d90000ff"},
    second:{text:"#383D41",bg:"#e2e3e5",border:"#6C757D"}
});

// https://www.douyin.com/video/[aweme_id]
let cleanUrl = url => {let x = new URL(url); x.search='';return x.toString()}
let extractPlayerAwemeInfo=(t=window?.player?.config?.awemeInfo)=>{if(!t||"object"!=typeof t)return null;const e=t.awemeId||t.groupId||"",a=t.itemTitle||t.desc||t.caption||"",i=t.video||{},r=Array.isArray(i.bitRateList)?i.bitRateList:[];let o=null,d=-1;for(const t of r){if(!t||"object"!=typeof t)continue;const e=t.dataSize??0;e>d&&(d=e,o=t)}const n=Array.isArray(o?.playAddr)&&o.playAddr[0]?.src||Array.isArray(i.playAddr)&&i.playAddr[0]?.src||t.download?.url||null,l=t.stats||{};return{create_time:t.createTime,item_title:a,aweme_id:e,url:n,mime:{duration:i.duration,data_size:o?.dataSize??i.dataSize,width:o?.width??i.width,height:o?.height??i.height},stat:{admire:l.admireCount??l.admire_count,collect:l.collectCount,cmt:l.commentCount,digg:l.diggCount,share:l.shareCount}}};
let isAwemeInfoReady=()=>{const e=window?.player?.config?.awemeInfo;return Boolean(e&&"object"==typeof e&&(e.awemeId||e.groupId))};
let watchAwemeInfo = async (
  waitingText = "Đang chờ awemeInfo...",
  timeoutMs = 15e3, intervalMs = 1e3
) => {
    if (isAwemeInfoReady()) {
        const info = extractPlayerAwemeInfo(window?.player?.config?.awemeInfo);
        const title = info?.item_title || info?.itemTitle || "";
        const sizeGb = ((info?.mime?.data_size ?? 0) / Math.pow(1024, 3)).toFixed(2);
        notify.notifyAction(`${title} ${sizeGb} GB`, "success", 3e3);
        return info;
    }
    const notifId=notify.showNotification(waitingText,{type:"info",loading:!0,sticky:!0});
    const start = Date.now();
    return new Promise((resolve, reject) => {
        const timer = setInterval(() => {
        if (isAwemeInfoReady()) {
            clearInterval(timer);
            notify.hideNotification(notifId);

            const info = extractPlayerAwemeInfo(window?.player?.config?.awemeInfo);
            const title = info?.item_title || info?.itemTitle || "";
            const sizeGb = ((info?.mime?.data_size ?? 0) / Math.pow(1024, 3)).toFixed(2);

            notify.notifyAction(`${title} ${sizeGb} GB`, "success", 5e3);
            resolve(info);
        } else if (Date.now() - start >= timeoutMs) {
            clearInterval(timer);
            notify.hideNotification(notifId);
            const err = new Error("Quá thời gian chờ awemeInfo");
            notify.notifyAction(err.message, "danger", 5e3);
            reject(err);
        }
        }, intervalMs);
    });
};
let createAwemeCopy = (awemeInfo) => {
    document.getElementById("aweme-copy-toast")?.remove();

    const title = awemeInfo?.item_title || awemeInfo?.itemTitle || "";
    const sizeGb = ((awemeInfo?.mime?.data_size ?? 0) / Math.pow(1024, 3)).toFixed(2);
    const url = awemeInfo?.url || "";
    const objectText = JSON.stringify(awemeInfo, null, 2);

    const copyText = async (text, label) => {
        try {
            if (navigator.clipboard?.writeText) {
                await navigator.clipboard.writeText(text);
            } else {
                const input = cre("textarea", {_attrs: {readonly: ""}, style: "position:fixed;left:-9999px;"}, text);
                document.body.append(input);
                input.select();
                const copied = document.execCommand("copy");
                input.remove();
                if (!copied) throw new Error("Không thể sao chép");
            }
            notify.notifyAction(`Đã sao chép ${label}!`, "success", 3e3);
        } catch (err) {
            notify.notifyAction(`Sao chép ${label} thất bại!`, "danger", 3e3);
        }
    };

    const closeToast = () => toast.remove();

    const closeButton = cre("button", {
        textContent: "×",
        title: "Đóng",
        style: "position:absolute;top:.35rem;right:.35rem;width:2rem;height:2rem;border:0;border-radius:50%;background:transparent;color:#383D41;font-size:1.35rem;line-height:1;cursor:pointer;",
        _evts: {click: closeToast}
    });

    const alert = cre("div", {
        role: "alert",
        style: "font-weight:bold;color:#155724;padding-right:2rem;",
        textContent: `${title} ${sizeGb} GB`
    });

    const urlValue = cre("span", {
        style: "display:block;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#04566A;",
        title: url,
        textContent: url
    });

    const urlCopy = cre("button", {
        textContent: "Copy",
        style: "flex:0 0 auto;padding:.35rem .65rem;border:1px solid #398B4B;border-radius:.25rem;background:#D4EDDA;color:#155724;cursor:pointer;",
        _evts: {click: () => copyText(url, "URL")}
    });

    const urlRow = cre("div", {
        style: "display:flex;align-items:center;gap:.5rem;margin-top:.75rem;padding:.5rem;border:1px solid #4A90E2;border-radius:.25rem;"
    }, urlValue, urlCopy);

    const objectCopy = cre("button", {
        textContent: "Copy",
        style: "align-self:flex-start;padding:.35rem .65rem;border:1px solid #398B4B;border-radius:.25rem;background:#D4EDDA;color:#155724;cursor:pointer;",
        _evts: {click: () => copyText(objectText, "object")}
    });

    const objectView = cre("pre", {
        style: "margin:0;max-height:12rem;overflow:auto;background:#f8f9fa;border:1px solid #dee2e6;border-radius:.25rem;padding:.5rem;font-size:.75rem;white-space:pre-wrap;word-break:break-word;",
        textContent: objectText
    });

    const objectRow = cre("div", {
        style: "display:flex;flex-direction:column;gap:.5rem;margin-top:.5rem;"
    }, objectView, objectCopy);

    const toast = cre("div", {
        _attrs: {id: "aweme-copy-toast", role: "dialog", "aria-label": "Thông tin aweme"},
        style: "position:fixed;right:1rem;bottom:1rem;z-index:10000;width:min(420px,calc(100vw - 2rem));box-sizing:border-box;padding:1rem;background:#ffffff;color:#383D41;border:1px solid #398B4B;border-radius:.5rem;box-shadow:0 .5rem 1.5rem rgba(0,0,0,.25);font-family:sans-serif;"
    }, closeButton, alert, urlRow, objectRow);

    document.body.append(toast);
};

let awemeInfo = null;
await watchAwemeInfo("Đang tải thông tin video...")
    .then(i=>{i.url=cleanUrl(i.url);awemeInfo = i;console.log("awemeInfo:", i.url)})
    .then(_=>createAwemeCopy(awemeInfo))
    .catch(err => console.warn(err.message));





