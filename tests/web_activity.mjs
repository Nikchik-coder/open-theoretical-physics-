import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
const code = await readFile(new URL('../web/activity.js', import.meta.url), 'utf8');
const {validateActivity, applyActivity, liveMarkup, liveSummary, startActivity} = await import(`data:text/javascript;base64,${Buffer.from(code).toString('base64')}`);
const now = new Date().toISOString();
const task = {key:'pilot:step', project:'pilot', project_title:'Pilot', id:'step', title:'Exact step', issue:18, status:'in-review', owner:'alice', claimed_at:now, last_activity_at:now, accepted_pr:null};
const feed = {schema_version:'public-activity/1', repository:'owner/repo', counts_24h:{claim_requests:1,proof_prs_merged:0}, updated_at:now, tasks:[task], events:[]};
const baseline = {repository:'owner/repo', generated_at:now, verification:'local-lean-check', counts:{ready:1,checked:0}, projects:[{id:'pilot', goal_status:'open', checked_count:0, ready_count:1, tasks:[{id:'step',issue:18,status:'ready',depends_on:[]}]}], live:feed};
assert.equal(validateActivity(feed, 'owner/repo'), feed);
for (const bad of [{...feed,repository:'evil/repo'}, {...feed,updated_at:'invalid'}, {...feed,tasks:[{...task,status:'lean-checked'}]}, {...feed,tasks:[task, task]}, {...feed,tasks:[{...task,issue:'18/../../evil'}]}, {...feed,tasks:[{...task,owner:'alice" onclick="bad'}]}]) assert.throws(() => validateActivity(bad,'owner/repo'));
const claimed = applyActivity(baseline, feed);
assert.equal(claimed.projects[0].tasks[0].status, 'in-review');
assert.equal(claimed.counts.ready, 0);
assert.equal(baseline.counts.ready,1);
const merged = applyActivity(baseline,{...feed,tasks:[{...task,status:'accepted',owner:null,accepted_pr:24}]});
assert.equal(merged.projects[0].tasks[0].status,'merged');
assert.equal(merged.projects[0].goal_status,'open');
assert.equal(merged.counts.checked,0);
const blocked = structuredClone(baseline);
blocked.projects[0].tasks[0].depends_on=['unproved'];
assert.equal(applyActivity(blocked,{...feed,tasks:[{...task,status:'ready',owner:null}]}).projects[0].tasks[0].status,'blocked');
const checked = structuredClone(baseline);
checked.projects[0].tasks[0].status='lean-checked';
assert.equal(applyActivity(checked,feed).projects[0].tasks[0].status,'lean-checked');
const preparation = structuredClone(baseline);
preparation.preparation = [{id:'pilot', scientific_status:'open', tasks:[{id:'step',issue:18,status:'ready',depends_on:[]}]}];
preparation.research_counts = {ready:1,reviewed_contributions:0};
const reviewedFeed = {...feed,tasks:[{...task,track:'preparation',status:'reviewed',owner:null}]};
const pendingReview = applyActivity(preparation,reviewedFeed);
assert.equal(pendingReview.preparation[0].tasks[0].status,'unverified');
assert.equal(pendingReview.preparation[0].scientific_status,'open');
assert.equal(pendingReview.research_counts.reviewed_contributions,0);
assert.equal(pendingReview.projects[0].tasks[0].status,'unverified');
preparation.preparation[0].tasks[0].depends_on=['unreviewed'];
assert.equal(applyActivity(preparation,{...feed,tasks:[{...task,status:'ready'}]}).preparation[0].tasks[0].status,'blocked');
const researchCode = await readFile(new URL('../web/research.js', import.meta.url), 'utf8');
const {researchMarkup, buildResearchSubmission, catalogProjects, catalogReadyTasks, taskInstruction} = await import(`data:text/javascript;base64,${Buffer.from(researchCode).toString('base64')}`);
const researchTask = {id:'formulation',title:'Define stability',kind:'formulation',status:'ready',issue:27,reviewer:'reviewer',milestone:'A precise question',deliverable:'A contract',depends_on:[],acceptance_criteria:[],brief_command:'third research brief spinning-wormhole:formulation',contributions:[]};
const discovery = {
    ...baseline, counts:{projects:2,ready:1,checked:1,targets:2},
    projects:[
        {id:'oscillator',name:'Oscillator',question:'Conservation?',discipline:'Mechanics',summary:'Energy',goal_status:'lean-checked',ready_count:0,checked_count:1,tasks:[{id:'energy',title:'Energy',status:'lean-checked'}]},
        {id:'acceleration',name:'Acceleration',question:'Work?',discipline:'Mechanics',summary:'Work',goal_status:'open',ready_count:1,checked_count:0,tasks:[{id:'work',title:'Work identity',status:'ready',issue:9,difficulty:'starter'}]},
    ],
    preparation:[{id:'spinning-wormhole',title:'Rotating wormhole stability',question:'Does rotation stabilize?',scope:'Numerical evidence only',version:2,known:[],uncertainties:[],sources:[],goal_status:'lean-checked',tasks:[
        researchTask,
        {...researchTask,id:'audit',title:'Audit instabilities',kind:'deep-research',issue:28,deliverable:'An obstruction analysis'},
        {...researchTask,id:'decomposition',title:'Propose a route',kind:'decomposition',status:'blocked',issue:29},
        {...researchTask,id:'unpublished',title:'Not published',issue:null},
    ]}],
};
const discoveryBefore = structuredClone(discovery);
assert.equal(catalogProjects(discovery).length,3);
assert.deepEqual(catalogProjects(discovery,'ready').map(p=>p.id),['acceleration','spinning-wormhole']);
assert.deepEqual(catalogProjects(discovery,'checked').map(p=>p.id),['oscillator']);
assert.equal(catalogProjects(discovery,'all','WORMHOLE')[0].track,'preparation');
assert.equal(catalogProjects(discovery,'all','obstruction')[0].id,'spinning-wormhole');
assert.equal(catalogProjects(discovery,'ready','deep-research').length,1);
assert.equal(catalogProjects(discovery,'checked','wormhole').length,0);
const researchCard = catalogProjects(discovery,'all','wormhole')[0];
assert.equal(researchCard.goal_status,'open');
assert.equal(researchCard.ready_count,2);
const discoveryMarkup = researchMarkup(discovery);
const proofPrompt = taskInstruction(discovery.repository, 9);
const researchPrompt = taskInstruction(discovery.repository, 27, 'preparation');
for (const prompt of [proofPrompt, researchPrompt]) {
    assert.ok(prompt.includes('https://raw.githubusercontent.com/owner/repo/main/AGENTS.md'));
    assert.ok(prompt.includes('stop without choosing another task'));
    assert.ok(prompt.includes('confirm ownership before starting'));
}
assert.ok(proofPrompt.includes('Issue #9 only'));
assert.ok(!proofPrompt.includes('docs/RESEARCH.md'));
assert.ok(researchPrompt.includes('research Issue #27 only'));
assert.ok(researchPrompt.includes('docs/RESEARCH.md'));
assert.ok(discoveryMarkup.includes(`data-copy="${researchPrompt}"`));
assert.equal(discoveryMarkup.match(/Copy task for your agent/g).length, 2);
assert.ok(!discoveryMarkup.includes('Issue #29 only'));
assert.ok(discoveryMarkup.includes(`id="${researchCard.href.slice(1)}"`));
const discoveredTasks = catalogReadyTasks(discovery);
assert.deepEqual(discoveredTasks.map(t=>t.issue),[9,27,28]);
assert.equal(discoveredTasks[0].href,'#/project/acceleration?task=work');
for(const task of discoveredTasks.filter(t=>t.project.track==='preparation')) assert.ok(discoveryMarkup.includes(`id="${task.href.slice(1)}"`));
assert.deepEqual(discovery,discoveryBefore);
const proposal = {title:'Rotating wormholes',question:'Can we establish stability? <script> & γ = −π',assumptions:'Numerical evidence: https://example.org/paper?v=2&x=1',decomposition_route:'I will provide a high-level decomposition',decomposition:'1. Define the question\n2. Audit evidence\n3. Propose a reduction',deep_research:'',scope:'Stability remains open.'};
const submission = buildResearchSubmission('owner/repo',proposal);
const submissionURL = new URL(submission.url);
assert.equal(submissionURL.origin,'https://github.com');
assert.equal(submissionURL.pathname,'/owner/repo/issues/new');
assert.equal(submissionURL.searchParams.get('template'),'research-goal.yml');
assert.equal(submissionURL.searchParams.get('question'),proposal.question);
assert.equal(submissionURL.searchParams.get('decomposition'),proposal.decomposition);
assert.equal(submissionURL.searchParams.get('decomposition_route'),proposal.decomposition_route);
assert.equal(submissionURL.searchParams.get('title'),'[Goal] Rotating wormholes');
assert.ok(!submissionURL.searchParams.has('agreement'));
assert.equal(submission.needsCopy,false);
assert.throws(()=>buildResearchSubmission('owner/repo',{...proposal,decomposition:''}),/Task breakdown/);
assert.throws(()=>buildResearchSubmission('owner/repo',{...proposal,decomposition_route:'invented route'}),/starting routes/);
for(const repo of ['javascript:bad','owner/repo?token=bad','evil.example/owner/repo']) assert.throws(()=>buildResearchSubmission(repo,proposal),/Invalid repository/);
for(const route of ['I would like help drafting a decomposition for my approval','Research is needed before I choose a decomposition route']) assert.equal(buildResearchSubmission('owner/repo',{...proposal,decomposition_route:route,decomposition:'I need help identifying useful stages.'}).needsCopy,false);
const longProposal = {...proposal,decomposition:'研究'.repeat(2000)+'\nFinal unresolved question.'};
const copiedSubmission = buildResearchSubmission('owner/repo',longProposal);
assert.equal(copiedSubmission.needsCopy,true);
assert.ok(copiedSubmission.draft.includes(longProposal.decomposition));
assert.equal(new URL(copiedSubmission.url).searchParams.has('decomposition'),false);
assert.ok(copiedSubmission.url.length<7000);
const markup = researchMarkup({...baseline,preparation:[{id:'pilot',title:'<script>bad</script>',question:'Open?',scope:'Limited',version:1,known:[],uncertainties:[],sources:[],tasks:[]}]});
assert.ok(!markup.includes('<script>'));
assert.match(markup,/Scientific question open/);
assert.match(markup,/Provide your own plan/);
assert.match(markup,/Ask for help drafting it/);
assert.match(markup,/Research needed first/);
const deepMarkup = researchMarkup({...baseline,preparation:[{id:'pilot',title:'Research',question:'Open?',scope:'Limited',version:1,known:[],uncertainties:[],sources:[],tasks:[{id:'research',title:'Deep research',kind:'deep-research',status:'ready',reviewer:'reviewer',milestone:'Audit',deliverable:'Report',depends_on:[],acceptance_criteria:[],brief_command:'third research brief pilot:research',contributions:[],research_brief:{question:'<img src=x onerror=bad>',decision_to_inform:'Next step',search_scope:['Primary sources'],stopping_rule:'Document gaps'}}]}]});
assert.ok(!deepMarkup.includes('<img'));
assert.match(deepMarkup,/Deep research brief/);
assert.match(deepMarkup,/Document gaps/);
const agreed = structuredClone(preparation);
agreed.preparation[0].tasks = [{id:'step',issue:18,status:'reviewed',depends_on:[]}, {id:'next',issue:19,status:'ready',depends_on:['step']}];
const heldFeed = {...feed,tasks:[{...task,status:'awaiting-author',track:'preparation',owner:null}, {...task,key:'pilot:next',id:'next',issue:19,status:'ready',owner:null}]};
validateActivity(heldFeed, 'owner/repo');
assert.deepEqual(applyActivity(agreed,heldFeed).preparation[0].tasks.map(t=>t.status),['awaiting-author','blocked']);
const state = {snapshot:feed,source:'live'};
assert.match(liveMarkup(state,baseline),/Proof PR in review/);
assert.match(liveSummary(state,'owner/repo'),/@alice/);
const expired = {...state,snapshot:{...feed,tasks:[{...task,claimed_at:'2020-01-01T00:00:00Z'}]}};
assert.match(liveSummary(expired,'owner/repo'),/No confirmed active claims/);
assert.match(liveMarkup({...state,error:true},baseline),/Refresh failed/);
const injected = {...state,snapshot:{...feed,tasks:[{...task,title:'<img src=x onerror=alert(1)>'}]}};
assert.ok(!liveSummary(injected,'owner/repo').includes('<img'));
// Network failures and older CDN responses retain the last good snapshot.
globalThis.document = {hidden:false,addEventListener(){}};
globalThis.window = {addEventListener(){}};
globalThis.setInterval = () => 0;
globalThis.fetch = async () => {throw new Error('offline');};
let last;
const refresh = startActivity(baseline, value=>{last=value;});
await new Promise(resolve=>setImmediate(resolve));
assert.equal(last.snapshot,feed);
assert.equal(last.error,true);
globalThis.fetch = async () => ({ok:true,json:async()=>({...feed,updated_at:'2020-01-01T00:00:00Z'})});
await refresh();
assert.equal(last.snapshot,feed);
assert.equal(last.connected,true);
assert.equal(last.error,false);
assert.match(liveMarkup(last,baseline),/Connected to the GitHub coordinator · newer build snapshot/);
globalThis.fetch = async () => ({ok:true,json:async()=>feed});
await refresh();
assert.equal(last.source,'live');
assert.equal(last.error,false);
globalThis.fetch = async () => ({ok:true,json:async()=>({...feed,updated_at:'2020-01-01T00:00:00Z'})});
await refresh();
assert.equal(last.snapshot,feed);
assert.equal(last.error,true);
console.log('Activity validation, proof boundaries, expiry, rendering and refresh checks passed.');
