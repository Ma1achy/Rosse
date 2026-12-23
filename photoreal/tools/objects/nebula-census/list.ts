import { ALL_SCENARIOS } from '../../../src/photometric/presets';
import { stellarBudget, galaxyInput } from '../../../src/photometric/physics/galaxy-model';
for (const s of ALL_SCENARIOS) { const p=s.params; const b=stellarBudget(p); const g=galaxyInput(p,true).phases;
 console.log(s.id,'|',s.label.slice(0,30),'|M*',b.stellarMass.toExponential(1),'B',p.bulge,'arms',p.arms,'floc',p.flocc,'bar',p.bar,'kn',p.knots,'|HI',g?.mHI.toExponential(1),'H2',g?.mH2.toExponential(1),'SFR',g?(g.mH2/g.depletion).toFixed(3):'-','merge',p.mergerSep??0, 'nS',p.nStellar);}
