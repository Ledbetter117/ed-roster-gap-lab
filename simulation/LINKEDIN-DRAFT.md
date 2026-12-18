# LinkedIn draft - simulation edition, not posted

I commissioned a simulation study in ED Roster Gap Lab around one question: when a staffing-rule checker and a language model look at the same schedule facts, do they find the same rule gaps?

The study used ten hypothetical staffing rules, 24 constructed schedules and 336 day-and-shift decisions. A rule detector matched a separately written reference on all 336. That shows the two implementations agree on these constructed cases. Clinical truth is a separate question this study does not test. Two local models then judged the same structured facts without seeing any answers.

Bolt agreed with the reference on 86.3% of decisions, which is exactly what a program that always answers "no gap" scores on this design, and it found 1 of the 46 gaps. Flint found 32 of the 46, with 219 false alarms and 71 answers that failed the required format. As such, the agreement number by itself would have ranked Bolt first, even though it found 1 gap in 46.

The schedules and rules are fictional, and the study does not establish clinical validity or safe staffing. The original human-judgment study remains a separate project.

The code and much of the writing were produced with AI assistance. The frozen protocol, raw model responses, tests and reproduction commands are in the repository.

Code and paper: https://github.com/Ledbetter117/ed-roster-gap-lab

Draft only. Not posted.
