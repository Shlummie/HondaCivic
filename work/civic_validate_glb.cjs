const fs=require('fs');
const path=require('path');
const validator=require('./civic-validator/node_modules/gltf-validator');
const out=path.join(__dirname,'..','outputs','2004-Honda-Civic-Coupe-Optimized');
(async()=>{
  const rows=[];
  for(let level=0;level<3;level++){
    const file=`2004_Honda_Civic_Coupe_LOD${level}.glb`;
    const report=await validator.validateBytes(new Uint8Array(fs.readFileSync(path.join(out,file))),{uri:file,maxIssues:10000});
    fs.writeFileSync(path.join(__dirname,`civic-gltf-validation-${process.argv[2]||'latest'}-LOD${level}.json`),JSON.stringify(report,null,2));
    const codes={};for(const m of report.issues.messages){codes[m.code]=(codes[m.code]||0)+1;}
    rows.push({level,errors:report.issues.numErrors,warnings:report.issues.numWarnings,infos:report.issues.numInfos,truncated:report.issues.truncated,codes,sample:report.issues.messages.slice(0,5)});
  }
  console.log(JSON.stringify(rows,null,2));
})().catch(e=>{console.error(e);process.exit(1)});
