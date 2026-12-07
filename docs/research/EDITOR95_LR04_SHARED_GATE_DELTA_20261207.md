# LR04 联合候选：共享验收增量（独立对照，待批准）
基线 8b46ede31ca4abde5d8f47f0f1fcd7d048082def。旧测试仍保留，不修改公共工作流、不降级旧路线或全量逐字校验。
下列三个断言需要精确补充才能令本联合候选通过旧专项；在本候选中以独立补丁供审查，不直接改原测试。任何整合需先确认这一增量。

## .github/qa/test_lr01_joint.cjs
```diff
-assert.equal(data.routes.length,1);const r=data.routes[0];assert.equal(r.id,'LR01');assert.deepEqual(r.valid_years,[1830,1831,1832]);assert.deepEqual(r.observations.map(o=>[o.year,o.vessel]),[[1830,'Jamesina'],[1831,'Red Rover'],[1832,'Sylph']]);
+const lr01Baseline=JSON.parse(cp.execFileSync('git',['show','8b46ede31ca4abde5d8f47f0f1fcd7d048082def:data/long-running-routes.json'],{encoding:'utf8'}));assert.deepEqual(data.routes.map(x=>x.id),['LR01','LR04-MADRAS','LR04-CALCUTTA']);assert.deepEqual(data.routes[0],lr01Baseline.routes[0]);assert.deepEqual(data.sources.slice(0,lr01Baseline.sources.length),lr01Baseline.sources);const r=data.routes[0];assert.equal(r.id,'LR01');assert.deepEqual(r.valid_years,[1830,1831,1832]);assert.deepEqual(r.observations.map(o=>[o.year,o.vessel]),[[1830,'Jamesina'],[1831,'Red Rover'],[1832,'Sylph']]);
```

## scripts/test_historical_routes_batch18.cjs
```diff
- // Every other serial file, including the unpublished crisis, remains byte-identical.
- if(p==='data/stories/serial/e19-t26-opium-wars-china-treaty-ports-1839-1899.json'&&read(p)!==old(p)){
-  assert.equal(cp.execFileSync('git',['hash-object',p],{encoding:'utf8'}).trim(),'e036e9ed51e962849c3a4c9d68b518635a71e2f1',p+' exact #841 T26 article');
+ // Add only the exact LR04 T03 joint article; every other serial file remains byte-identical.
+ if(p==='data/stories/serial/e19-t26-opium-wars-china-treaty-ports-1839-1899.json'&&read(p)!==old(p)){
+  assert.equal(cp.execFileSync('git',['hash-object',p],{encoding:'utf8'}).trim(),'e036e9ed51e962849c3a4c9d68b518635a71e2f1',p+' exact #841 T26 article');
+ }else if(p==='data/stories/serial/e19-t03-indian-indenture-plantation-labour-1834-1899.json'&&read(p)!==old(p)){
+  assert.equal(cp.execFileSync('git',['hash-object',p],{encoding:'utf8'}).trim(),'44ca70d554ddeec7577a3af16cc65a7223edc447',p+' exact LR04 T03 joint article');
```

## scripts/test_historical_routes_batch19.cjs
```diff
- // Every other serial file, including the unpublished crisis, remains byte-identical.
- if(p==='data/stories/serial/e19-t26-opium-wars-china-treaty-ports-1839-1899.json'&&read(p)!==old(p)){
-  assert.equal(cp.execFileSync('git',['hash-object',p],{encoding:'utf8'}).trim(),'e036e9ed51e962849c3a4c9d68b518635a71e2f1',p+' exact #841 T26 article');
+ // Add only the exact LR04 T03 joint article; every other serial file remains byte-identical.
+ if(p==='data/stories/serial/e19-t26-opium-wars-china-treaty-ports-1839-1899.json'&&read(p)!==old(p)){
+  assert.equal(cp.execFileSync('git',['hash-object',p],{encoding:'utf8'}).trim(),'e036e9ed51e962849c3a4c9d68b518635a71e2f1',p+' exact #841 T26 article');
+ }else if(p==='data/stories/serial/e19-t03-indian-indenture-plantation-labour-1834-1899.json'&&read(p)!==old(p)){
+  assert.equal(cp.execFileSync('git',['hash-object',p],{encoding:'utf8'}).trim(),'44ca70d554ddeec7577a3af16cc65a7223edc447',p+' exact LR04 T03 joint article');
```
