// Job fields: [id, label, group, title pattern]. A role can match several.
export const TR=[
['da','Data analyst','Data and AI',/\b(data|business intelligence|bi|analytics|reporting|insights?|operations|marketing|product|healthcare|decision) (&|and )?(\w+ )?(analyst|analytics|intelligence)|\banalytics\b|\bbi\b|data analy|tableau|power bi|[-–] data\b|data (operations|quality|governance|management)|\bgis\b/i],
['ds','Data science','Data and AI',/data scien|applied scien|decision scien|statistic|biostat|econometric/i],
['ml','AI and machine learning','Data and AI',/machine learning|\bml\b|\bai\b|artificial intel|\bllm|deep learning|computer vision|\bnlp\b|perception|reinforcement|gen ?ai|agentic/i],
['de','Data engineering','Data and AI',/data (engineer|platform|infrastructure|pipeline|warehouse|architect)|\betl\b|database/i],
['rs','Research','Data and AI',/research|scientist|phd/i],
['sw','Software engineering','Software',/software|\bswe\b|\bsde\b|back-?end|full-?stack|developer|programmer|application engineer/i],
['wm','Web and mobile','Software',/front-?end|full-?stack|\bweb\b|\bios\b|android|mobile|\bui\b/i],
['cl','Cloud and IT','Software',/cloud|devops|\bsre\b|reliability engineer|infrastructure|network|systems admin|\bit\b|information technology|help ?desk|technical support/i],
['se','Security','Software',/security|cyber|\bsoc\b|threat|penetration/i],
['qa','Testing and QA','Software',/\bqa\b|quality assurance|\btest(ing)?\b|\bsdet\b|automation/i],
['pm','Product management','Product and design',/product (manage|owner|operation|strateg|develop)|\bapm\b|program manage|project manage|technical program/i],
['ux','UX and design','Product and design',/\bux\b|\bui\b|user (experience|research)|product design|interaction design|(web|digital|graphic|experience|application) designer|human factors|visual design/i],
['ba','Business and strategy','Product and design',/business (analy|system|operation|develop|process)|consult|strategy|solutions? (engineer|architect|consult|analyst)|operations (analyst|intern)|marketing|growth|supply chain/i],
['ee','Electrical and chips','Hardware',/electrical|electronic|\basic\b|\bfpga\b|silicon|\brtl\b|circuit|analog|\bsoc\b|\bvlsi\b|\brf\b|semiconductor|verification|power (system|electronic)|hardware/i],
['me','Mechanical and aerospace','Hardware',/mechanic|aerospace|thermal|\bstructur|propulsion|manufactur|robotic|industrial engineer|process engineer|quality engineer/i],
['em','Embedded systems','Hardware',/embedded|firmware|controls? |avionics|\bplc\b/i],
['qt','Quant and trading','Quant finance',/quant|trading|trader|\brisk\b|financial (analy|engineer)|actuar|portfolio/i]];
