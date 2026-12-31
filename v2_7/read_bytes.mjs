import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
const [image,id]=process.argv.slice(2);
const runtime=process.env.KNOLO_RUNTIME||'/tmp/knolo-v2-runtime';
const {openKnowledgeImageV5}=await import(pathToFileURL(path.join(runtime,'node_modules/@knolo/core/dist/index.js')).href);
const reader=openKnowledgeImageV5(readFileSync(image));const object=reader.getObject(id);
if (!object||object.kind!=='chunk') throw Error('missing chunk');
console.log(JSON.stringify({stateRoot:reader.stateRoot,objectId:object.id,base64:Buffer.from(object.bytes).toString('base64')}));
