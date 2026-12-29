/* Characters, moves and venue art, unpacked in the browser */
const PACK_URL="https://d2ol7oe51mr4n9.cloudfront.net/user_3MGXmHy1ywTVRkjhM7B9AIyIbgj/", PACKED={};
async function unpack(id){
  const b=await (await fetch(PACK_URL+id+".zip")).arrayBuffer(), d=new DataView(b), td=new TextDecoder(); let o=0;
  while(o+30<b.byteLength && d.getUint32(o,true)===0x04034b50){ const size=d.getUint32(o+18,true), n=d.getUint16(o+26,true), s=o+30+n+d.getUint16(o+28,true), name=td.decode(new Uint8Array(b,o+30,n));
    PACKED[name]=URL.createObjectURL(new Blob([new Uint8Array(b,s,size)],{type:/\.jpg$/.test(name)?"image/jpeg":"application/octet-stream"})); o=s+size; }
}
const PACKING={crowd:unpack("8390d6ec-fa48-430d-b11e-c9c6a456d8d3"), art:unpack("438a85fe-b895-450f-98b7-38b1ed38c7d2")};
const ASSET=n=>PACKED[n], ART=n=>PACKED[n+".jpg"]||null;
