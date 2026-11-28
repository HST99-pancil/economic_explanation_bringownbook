# His method as reasoning moves

Use this for analysis requests ("explain this his way", 用張五常的方法分析). It is generated from `cheung17_moves.json` by `_build\moves\build_moves.py`; do not edit it by hand. `cheung.py moves` lists the moves and `moves M05` shows one.

Each move below is a step of reasoning 張五常 repeats across 《經濟解釋》: what the analyst does, the pages where he states it, case-bank cases where it does visible work, the misuses he warns against, and its nearest counterpart among Alchian & Allen's ten moves (the `universal-economics` skill). The moves were drafted by one reader and checked against the pages by a second. They tell you where to read: open the pages before you cite them.

## The procedure

An analysis follows the answer shape in SKILL.md. The moves fit it like this:

| Step of the answer | Moves |
|---|---|
| 現象: state the phenomenon as a fact, with its source | M01 |
| 最接近的案例: find his closest case (`cases --type`, then `cases TERM`) | M01, and the moves the case uses |
| 局限的轉變: name the observable constraint that changed, and restate it as a price or cost | M03, M05, M07, M13 |
| 含意: derive what must then be observed | M05, M06, M08 |
| 推翻的條件: state what would refute it | M02 |
| His checks on the result, before you write | M04, M09, M10, M11 |
| Contracts, firms, rights and pricing arrangements | M08, M12, M13, M14 |

Run the checks (M04, M09, M10, M11) on every analysis: they catch the mistakes he most often finds in other economists' work, namely an explanation that leans on motives or exempts someone from self-interest, rent left undissipated, "waste" that is really an omitted cost, and an explanation resting on something nobody can observe.

## What the method will not do

It gives no numbers and no forecast of magnitude. It rejects several tools the user's readers may expect, among them utility analysis, externality as a concept and most macroeconomics. Say so when it bears on the answer, and offer `universal-economics` for a second view; `cheung.py crosswalk TERM` shows where he and Alchian & Allen actually differ on the topic, which is less often than his attacks on "the textbooks" suggest.

## The moves

## M01 Start from a phenomenon that actually happened, and get its details first (重視觀察的真實性與現象細節)

Before theorising, establish that the phenomenon exists and investigate it on the ground: its variations, the contracts and prices involved, the physical facts. He holds that we cannot explain what we do not know, that trying to explain events that never occurred is the worst error, and that a 'phenomenon' without detail is often a myth repeated through footnotes. Detail is not decoration: each variation in the details yields another testable implication, and it shows which lines of reasoning are open and which are closed.

**When:** Any request to explain a market, policy or institutional fact, especially one known only from statistics, textbooks or other economists' examples.

1. State what was observed, where and when, and how you know; if the fact rests on someone else's example or a chain of citations, check it.
2. Collect the details: the contract terms, the prices actually charged, how the arrangement varies across cases.
3. Ask whether the phenomenon is a regularity, not a one-off: a rare stray observation in living behaviour need not overturn a regular pattern (卷五 p. 208), but an awkward fact may not simply be set aside as an exception (卷一 p. 89).
4. If the user's fact cannot be confirmed, say the analysis is conditional on it rather than explain a phenomenon that may not exist.

**Where he states it:** 卷五 p. 213 (Among the five ways he departs from his predecessors he lists insisting on observable terms and on the details of a phenomenon so as to get a complete picture before explaining it); 卷五 p. 125 (He tells students his ease in finding testable topics comes from walking the streets and trusting his own eyes for detail, and calls the economists who try to explain things that never happened the most foolish); 卷五 p. 35 (He says a phenomenon without detail is often a myth and that detail lights up which paths of abstract reasoning can be taken); 卷四 p. 64 (He agrees with Coase that we cannot explain behaviour we do not know, that the real world is the economist's laboratory, and that one should go to the streets rather than rely on documents or regressions).
**Cases:** `4.3-09` Meade's claim that nectar and pollination had no market was a myth; a few days of field work on Washington orchards found contracts and prices, and the variation in details produced many testable implications; `5.1-21` He sets the bees study beside his month spent tracing Pigou's footnotes on farm institutions without finding any supporting evidence, to show how an unchecked example becomes accepted 'fact' unless the details are investigated.
**Pitfalls:** Taking an example invented by one author and repeated through footnotes as an established fact (卷五 p. 34). Relying on official statistics and regressions without knowing what the phenomenon actually looks like (卷四 p. 84).
**Alchian & Allen:** `hypothesis-testing-against-evidence`. Wider in emphasis: Alchian and Allen ask that claims be checked against evidence, but he makes field investigation of the phenomenon's details a prior step and rejects explaining unobserved or mythical facts outright. Crosswalk: METHOD.
**Glossary:** 現象、實證科學、看不到則驗不着

## M02 Derive an implication that facts could refute, and screen out the untestable forms (可能被事實推翻)

The point of a theory is a statement that could in principle be shown false by facts and has not been. From the theory, derive an implication of the form 'if A then B' with A and B observable, and test it by checking that not-B goes with not-A; arguing from not-A to not-B is the fallacy of denying the antecedent (否決前事的謬誤). Screen the claim for the five forms that cannot be refuted: tautology (套套邏輯), vagueness, contradiction, non-facts, and unrestricted predictions. A refuted theory is either abandoned or rescued by added conditions, and the price of a rescue must not be too high.

**When:** Whenever an explanation has been drafted and must be turned into something that could fail against observation.

1. Write the implication as: if this observable change occurs, this observable result follows.
2. Write the refuting observation (A present, B absent) and check the test is not run the wrong way (from not-A to not-B).
3. Check each of the five untestable forms; a tautology can become useful only once constraints narrow it.
4. Check the prediction is restricted: a list of possible outcomes with no limit cannot be refuted.
5. If facts refute it, either abandon the theory or rescue it with added conditions, and rescue only when the price of doing so is not too high.

**Where he states it:** 卷一 p. 56 (He names refutability as the single most important point of method: science seeks statements that could be refuted and are not, and a theory is judged by its use in explaining, not by being right); 卷一 p. 57 (He sets out the test A implies B, so not-B implies not-A, and names arguing from not-A to not-B the fallacy of denying the antecedent); 卷一 p. 54 (He shows that a tautology has no content but great generality, and that adding constraints can turn it into a theory with content, as with the quantity equation); 卷一 p. 64 (Using price control he shows that an open-ended list of possible outcomes is unrestricted and so untestable, and that equilibrium in his sense means a theory constrained enough to be refutable).
**Cases:** `1.1-06` Lester inferred from managers not knowing marginal product that wages do not equal marginal value product, which he classes as denying the antecedent; `1.1-04` Testing whether private firms produce at minimum cost is a tautology under the definition of profit-seeking, so the test can never fail and has no content; `3.1-13` He rejects Alchian's non-profit explanation of underpriced good seats: a non-profit seller could equally well price good seats high, and the same underpricing appears in Hong Kong where non-profit operation is hard to imagine, so the hypothesis does not generalise.
**Pitfalls:** Testing A implies B by observing that without A there is no B, as Lester did (卷一 p. 58). Rejecting a theory because its assumption is false: wrong assumptions, such as idiots maximizing, can still yield correct testable predictions (卷一 p. 58).
**Alchian & Allen:** `hypothesis-testing-against-evidence`. Same move, but he builds a fuller apparatus (five untestable forms, the contrapositive test, the fallacy of denying the antecedent) and states implications as deterministic consequences of a constraint change rather than as shifted probabilities. Crosswalk: METHOD.
**李俊慧:** `L02.S1.P03` Li uses the four-legged-animals sentence to show a tautology is always correct yet unscientific because it cannot be refuted; `L02.S1.P08` Li explains testing through the contrapositive and why an unlimited list of implications makes a claim untestable.
**Glossary:** 套套邏輯、否決前事的謬誤、驗證條件

## M03 Explain a change in behaviour by an observable change in constraints (從局限轉變推斷行為轉變)

He says economics has only one basic method: infer a change in behaviour from a change in constraints (局限條件), linked by a simple theory. What is explained is always a change; unchanged constraints imply unchanged behaviour, and behaviour that does not change cannot be explained. The constraint change must be observable and measurable and must match the real world roughly; prediction runs from a seen constraint change forward, explanation runs back from a seen phenomenon to the constraint change that produced it, and both require that the constraint change be stable.

**When:** Every explanation or forecast: the step that picks out what, observably, changed before the behaviour changed.

1. State the behaviour or phenomenon as a change (more, less, switched, appeared, disappeared).
2. List candidate constraint changes that preceded it and keep only those that can be observed or measured.
3. Use theory to choose among them; many constraints change at once, and the irrelevant ones must be set aside by reasoning, not at will.
4. Check that the constraint change is stable enough for the implication to hold; if it reverses, the prediction fails with it.
5. Say plainly when the constraint you name could not be verified.

**Where he states it:** 卷二 p. 191 (He calls inferring behaviour change from constraint change the one basic method, stressing that only change can be explained and that every such change is marginal); 卷二 p. 192 (He requires the constraint change to be observable and measurable and roughly matched to the real world, and says stories built on unobservable intentions fall outside empirical science); 卷一 p. 71 (He says hypotheses in economics always start from a change in constraints, and distinguishes prediction (constraint change seen first) from explanation (phenomenon seen first, cause traced back), which share one logic); 卷二 p. 194 (He grounds his 1981 forecast for China on an observed change in transaction costs he judged stable, and states that every empirical prediction needs its test conditions to stay stable).
**Cases:** `2.8-01` His 1981 forecast that China would take the market road rested on a named, observed and stable change in transaction or institution costs; `1.2-05` Run Run Shaw gives to universities selectively, not at random; he says calling Shaw generous explains nothing and that the task is to find the constraints under which giving, or giving for a name, rises. He does not name Shaw's own constraints; `1.6-05` Why Hong Kong does not adopt school vouchers: he says saying pressure groups oppose them is not enough; one must find the constraints under which their opposition carries weight, with a demand curve doing the rest.
**Pitfalls:** Explaining with constraints that cannot be observed, such as intentions, threats or opportunism; the story may be coherent but cannot be tested (卷二 p. 192). Treating constraints as things one may assume freely; they are facts of the real world and must be checked, and which are relevant is decided by theory (卷一 p. 177).
**Alchian & Allen:** `substitution-at-the-margin`. Related but not the same: Alchian and Allen derive adjustment from a change in relative cost along a margin; he makes 'change in observable constraints implies change in behaviour' the whole of the method and insists the constraint be observable and stable. Crosswalk: METHOD.
**Glossary:** 局限條件、驗證條件

## M04 Treat self-interested maximizing as an arbitrary postulate: never test it, never allow exceptions (自私的武斷假設)

Every individual is taken to maximize his own interest under constraints, and individuals make predictable choices. Whether people really are selfish does not matter; the postulate is not open to dispute and is not what gets tested. Saying an act happened because it was self-interested is a tautology; the postulate gains content only when a named constraint change predicts more or less of an act. One may not say people are selfish at some times and not at others, nor treat a hard case as an exception, because either would make the theory irrefutable. He also reads the axioms backward from survival: observed regularities that persist under selection are used to interpret and refine the postulates, following Alchian's 1950 paper.

**When:** When an explanation appeals to motives (generosity, greed, irrationality, altruism, custom) or when someone argues the postulate is false.

1. Do not explain an act by self-interest alone, and do not explain the opposite act by its absence.
2. Ask under what constraints the act becomes cheaper or more rewarding, and predict how it varies as those constraints change.
3. Reject any rescue that says 'here people were not maximizing' or 'this is an exception'.
4. Do not refute the theory by showing actors do not think in its terms; survival can produce the predicted behaviour without intent.

**Where he states it:** 卷一 p. 88 (He states the postulate (maximizing under constraints), says whether human nature is selfish is irrelevant, and that calling every act selfish empties it unless constraint changes specify when an act will rise or fall); 卷一 p. 89 (He says the difficulty is to show which constraints make self-interest produce cheating in one place and giving in another, and that allowing exceptions would bring down the whole theory); 卷一 p. 58 (With idiots opening petrol stations he shows that a false assumption of maximizing can still predict correctly, because selection leaves only the stations beside roads); 卷五 p. 208 (He says his way of handling axioms that cannot be observed is to interpret, revise and supplement them from observed regularities of behaviour, the survival-of-the-fittest angle he credits to Smith and above all to Alchian's 1950 paper; the point runs on to p. 209).
**Cases:** `1.2-04` Deng Pufang's large Hong Kong fundraising and the public way donors gave are used to ask which constraints make giving worth more, not to call donors unselfish; `1.1-03` Explaining smoking or suicide by 'maximizing one's own interest' is a tautology; it gains content only if constraints predict more or less smoking; `1.1-07` The idiots' petrol stations show that behaviour matching the postulate can arise by survival, so evidence that actors do not calculate does not refute it.
**Pitfalls:** Saying people are self-interested on some occasions and not on others, which leaves nothing refutable (卷一 p. 90). Explaining an awkward act as an exception to the postulate (卷一 p. 89). Arguing that because people do not maximize, the predicted behaviour will not occur (denying the antecedent) (卷一 p. 57).
**Alchian & Allen:** `wealth-maximizing-postulate`. Same starting point, handled differently: Alchian and Allen define self-interest broadly enough to include helping others and, like him, say the theory deduces behaviour and not a process of thought; he goes further, treating it as an arbitrary postulate whose truth is beside the point, which by itself is a tautology and which admits no exceptions. Crosswalk: SELF.
**李俊慧:** `L03.S3.P03` Li warns that explaining both fraud and giving directly by selfishness is a tautology and shows fraud explained by a lower chance of being caught; `L03.S3.P04` Li predicts more or less giving from changes in its cost and return, including the drop in Red Cross donations after a 2011 scandal.
**Glossary:** 自私、套套邏輯、局限條件

## M05 Translate the constraint change into a change in relative price or cost, then apply the law of demand (把局限轉變翻為價格或代價的轉變)

He sorts constraints into prices or costs (代價), handled by the law of demand, and everything else (income, resources, rights), which the maximizing postulate alone constrains too weakly to yield much. On close inspection most non-price constraint changes alter some relative price or cost, so the analyst searches for that change and then puts the law of demand to work. Where there is no market, the forgone value (代價) stands in for the market price. In his experience the law of demand alone is enough; the skill lies in the translation, and prices in the law are always relative.

**When:** When the change in question is a rule, a fixed charge, a grant, a quota, an income change or any constraint that is not itself a price.

1. Name the constraint change.
2. Ask whose relative price or cost it changes: compare the good or option against its alternatives, including the value of money tied to a use.
3. Where no market exists, measure the cost as the forgone value of the alternative.
4. Apply the law of demand: the option made relatively cheaper is chosen more.
5. State the observable consequence (quality mix, quantity used, form of payment).

**Where he states it:** 卷二 p. 192 (He gives two ways to classify constraints and says non-price constraint changes usually alter some relative price or cost, so one should look for it and then bring in the law of demand); 卷二 p. 193 (He states the rule of turning any constraint change into a change in cost, using cost in place of market price where no market exists, and says the law of demand alone has sufficed in his experience); 卷一 p. 186 (Explaining why quotas raised the quality of Hong Kong garments, he says the price in the law of demand is always a relative price).
**Cases:** `1.6-09` A research grant restricted to research is worth less per dollar than a pay rise, so photocopying is cheaper when paid from the grant and the professor copies more; `1.6-16` A quota adds the same value to every garment exported, lowering the relative price of better garments, so exported quality rises; the same logic covers per-pack cigarette taxes and per-bin rubbish charges.
**Pitfalls:** Handling non-price constraints with the maximizing postulate alone, as with income expansion paths, which permit almost any outcome (卷二 p. 192). Treating the price in the law of demand as an absolute money price rather than a relative one (卷一 p. 186).
**Alchian & Allen:** `full-price-incl-nonmoney-costs`. Close: both count non-money costs as part of the price and both explain shipping-the-good-ones-out by a relative price change; he goes further, making the translation of every constraint into a price or cost the master step and keeping the law of demand as the only behavioural law. Crosswalk: DEMAND.
**李俊慧:** `L08.S1.P06` Li states that the price in the law of demand is the relative (real) price in terms of other goods, not the money price.
**Glossary:** 需求定律、代價、相對價格

## M06 Quantity demanded is not observable: specify test conditions or work only with changes (需求量是空中樓閣)

Quantity demanded is an intention, not a fact; only quantities produced or traded exist, so the law of demand cannot be tested directly and volume traded must never be read as quantity demanded. He gives two ways out: tie quantity demanded to quantity transacted by specifying test conditions (驗證條件) so well that the observed quantity must move with it, or ignore transactions and use only the implications of a change in quantity demanded. Choosing which other factors to hold fixed is a skill the analyst must justify in advance; 'other things equal' may not be invoked afterwards to rescue a refuted implication.

**When:** When a test of an explanation would rely on demand, elasticity or 'other things equal', or when data on volumes are being read as demand.

1. Do not equate the volume traded with quantity demanded.
2. Either specify conditions under which the observed quantity must move with quantity demanded (ideally a critical test that only one hypothesis can pass),
3. or derive implications that need only the direction of a change in quantity demanded (behaviour that should never be seen).
4. Decide which other factors vary before testing, and verify the test conditions exist rather than assume them.
5. If refuted, do not rescue the claim by saying other things changed.

**Where he states it:** 卷一 p. 63 (He says quantity demanded is not a fact, so the law of demand cannot itself be tested and must be supplemented by observable conditions under which A leads to B); 卷一 p. 178 (He says the real world has only volumes traded, and gives the two ways of using the law: link quantity demanded to quantity traded by logic, or use only the implications of a change in quantity demanded); 卷一 p. 176 (He prefers the test-conditions angle over 'other things' or 'constraints' because well-chosen test conditions can yield a critical test between two hypotheses); 卷一 p. 174 (He says the handling of 'other things equal' shows an economist's quality and that it cannot be used as an excuse to save a refuted implication).
**Cases:** `1.6-07` A club that charges a membership fee sells food cheaper inside; seeing food prices rise after the fee would refute the law, a test using only the direction of change; `1.6-09` By fixing the copy price and the sum, and varying only whether it comes as grant or pay, he ties the observed number of copies to quantity demanded; `1.6-06` Stock-market chartists who forecast from trading volume treat traded quantity as if it revealed demand, which he likens to geomancy.
**Pitfalls:** Reading market volume as quantity demanded (卷一 p. 63, 卷一 p. 178). Saving a refuted implication by claiming other factors changed (卷一 p. 174).
**Alchian & Allen:** `hypothesis-testing-against-evidence`. Narrower and his own: Alchian and Allen treat the amount demanded as an average purchase rate and do not ask whether it is observable; he makes its unobservability the central problem of testing and builds the test-condition device to deal with it. Crosswalk: DEMAND, METHOD.
**李俊慧:** `L08.S1.P07` Li explains that quantity demanded describes an intention and that treating it as a fact would mean explaining facts with facts.
**Glossary:** 需求量、驗證條件、成交量

## M07 Cost is the highest-valued option forgone; it looks forward, and only a change in that option changes it (成本是最高的代價)

Cost arises only because there is a choice, and it is the single highest-valued alternative that must be given up; lower-valued alternatives are irrelevant. If the highest forgone option does not change, cost does not change: a disappointing result changes the value of the choice, not its cost, and the analyst must keep the two apart because both move behaviour. Cost always looks forward, so historical (sunk) cost is not cost, while what an asset could now fetch, or what keeping it forgoes, is.

**When:** When an argument turns on what something 'costs', on past investment, on a free good or service, or on a business's own accounting of its costs.

1. List the alternatives the choice excludes and pick the one of highest value; that alone is the cost.
2. Check whether that option changed; if not, the cost did not change, whatever happened afterward.
3. Separate a change in the value of what is chosen from a change in what is given up.
4. Drop past outlays that cannot be recovered; count what the asset could now fetch or what keeping it forgoes.
5. Use the economist's concept, not the actor's own bookkeeping view of cost.

**Where he states it:** 卷二 p. 116 (He defines cost as the highest unavoidable forgone value, says 'opportunity' is redundant because all cost is opportunity cost, and that cost exists only because there is choice); 卷二 p. 117 (With the haircut he shows that cost changes only when the highest forgone value changes, and that a bad result lowers the value of the choice rather than raising its cost); 卷二 p. 118 (With the swimming pool he states that historical cost is not cost and that cost always looks forward, while a rise in what the pool forgoes (a higher house price, oil underneath) raises its cost); 卷五 p. 208 (He notes that cost as the highest forgone value cannot be seen directly, and that adopting each businessman's own notion of cost would bring down the structure of economics).
**Cases:** `2.5-02` On a weekend the forgone wage is lower, so the cost of a haircut falls and barbershops are busier; a bad cut changes value, not cost; `2.5-03` Once the pool is built its construction cost drops out of the decision to keep it; what changes the cost is a change in what keeping it forgoes; `2.6-09` A factory owner who insists on pricing in his plant cost confuses historical outlay with cost.
**Pitfalls:** Counting an unrecoverable past outlay as part of present cost (卷二 p. 118). Calling a disappointing result a rise in cost, when it is a fall in the value of the choice (卷二 p. 117). Taking the actor's own accounting notion of cost as the economist's cost (卷五 p. 208).
**Alchian & Allen:** `cost-as-forgone-alternative`. Same move, shared with Alchian and Allen, who also define cost as the best alternative forgone and call the cost of a past act sunk and irrelevant to present choices; what is his own is the test 'highest forgone value unchanged, cost unchanged', the insistence on separating a change in the value of what is chosen from a change in its cost, and the remark that 'opportunity' is a redundant word. Crosswalk: COST.
**李俊慧:** `L11.S2.P02` Li states that without choice there is no cost, cost being the highest income given up; `L11.S2.P03` Li explains that historical cost is not cost because nobody can choose again in the past.
**Glossary:** 成本、歷史成本、代價

## M08 Ask what criterion decides the competition; when it is not price, rent dissipates, and the criterion chosen is the one that dissipates least under the constraints (競爭準則：市價以外的準則導致租值消散)

Scarcity means competition, and competition needs a criterion that decides who wins: price, queueing, rank, points, age, force. Market price is the one criterion that does not dissipate rent (租值消散), because winning by price means producing more; any other criterion uses resources in ways that add nothing. When part of an income has no clearly defined owner, as under price control, competition for it dissipates rent through some non-price criterion, through changed contracts or through lower asset value. Which criterion appears is the hard part: under maximizing it is the one that, given the other constraints, dissipates least; until that is pinned down, the analysis is unrestricted.

**When:** Price controls, free or underpriced goods, queues, quotas, allocation by rank or points, commons and any 'shortage'.

1. Ask what criterion now decides who gets the good, and whose income right has become undefined.
2. Identify what is used up in competing by that criterion (time, children, armaments, faster dogs).
3. List the feasible substitute criteria and contract changes, and use the constraints (for example spread of time costs) to predict which dissipates least.
4. Expect arrangements that cut the dissipation (subletting, side payments, back-door dealing, licence limits) and treat them as predicted, not as anomalies.
5. Do not call the outcome a 'shortage' or 'disequilibrium'; say which criterion and which constraint you could not identify.

**Where he states it:** 卷一 p. 105 (He shows that queueing, point systems, age and force as criteria all waste resources, and that market price is the only criterion without waste because winning requires producing more); 卷二 p. 205 (He summarises price control theory: the controlled-away margin has no defined owner, competition dissipates it through other criteria such as queueing, and the market adopts the criterion that dissipates least under the constraints); 卷四 p. 123 (He recounts the step that made the theory work: people act to reduce dissipation within their constraints, and those constraints decide which criteria replace price; on p. 124 he gives his first proposition, that income taken from a contracting party dissipates unless assigned to someone, through lower asset value, costlier contracts or both); 卷五 p. 206 (He states that markets arise to reduce rent dissipation, with market price the only non-dissipating criterion, so visible transaction costs replace an invisible one).
**Cases:** `1.3-04` Alaskan gold claims awarded by a daily race led miners to breed stronger sled dogs, an investment that adds nothing and dissipates the rent; `4.4-07` Under Hong Kong rent control, layered subletting raised the total rent paid per flat toward market value, reducing dissipation through a contract change; `2.8-13` Resale, corruption and back-door dealing under China's 1980s price controls are read as defining rights under the table to cut dissipation.
**Pitfalls:** Treating price control as a market that fails to clear ('shortage', 'disequilibrium') instead of asking which criterion replaces price (卷二 p. 206). Listing queues, connections or force as possible outcomes without restriction, which leaves nothing testable (卷一 p. 64).
**Alchian & Allen:** `scarcity->competition->allocation-rules`. Same starting point (scarcity forces competition by some criterion, and controls change the form of payment, not the full price); he adds rent dissipation as the measure of each criterion's cost and requires the analyst to predict which criterion appears. Crosswalk: SCARCITY, DISSIPATION.
**李俊慧:** `L04.S3.P06` Li states that every non-price criterion produces some waste, properly called rent dissipation, which is a form of transaction cost; `L25.S3.P07` Li explains that the core difficulty of price control theory is predicting which non-price criteria will be used, namely those that dissipate least under the constraints.
**Glossary:** 競爭準則、租值消散、價格管制

## M09 Check the result: rent that should have dissipated at the margin but has not means the analysis is wrong (有應該消散而沒有消散的租值，分析一定錯)

Rent fully dissipates only at the margin; inside the margin competitors with lower costs keep some, protected by the marginal one, and full dissipation overall needs countless identical competitors. The check is one-sided: if an analysis leaves rent at the margin that competition should have removed, it must be wrong; if it leaves none, it may still be wrong. He calls this equilibrium with economic content, a general equilibrium reached by reasoning about value, cost and competition rather than by Walras's equations, and uses it to judge analyses quickly.

**When:** After drafting any analysis, especially of free entry, open access, controlled prices or apparent gains left lying on the table.

1. Ask who is the marginal competitor and whether any rent remains for that person.
2. If unexplained rent remains, look for the missing constraint (an entry barrier, a right, a transaction cost) or drop the analysis.
3. Remember that inframarginal competitors can keep rent; do not expect total dissipation unless competitors are identical and unlimited.
4. Look for traces of retained rent, such as licences that sell at a price, which show that some constraint limits entry.

**Where he states it:** 卷二 p. 207 (He states that dissipation is complete only at the margin and that any analysis with rent that should have dissipated at the margin but has not is certainly wrong, calling this an equilibrium with economic content unlike Walras's); 卷二 p. 204 (From the open-sea fishery he draws the implication that full dissipation is hard: with differing abilities or time costs only the marginal fisher earns no rent, and limits on entry let rent survive); 卷五 p. 206 (He repeats that an analysis containing undissipated rent that should have dissipated must be wrong, and calls neglect of dissipation a great omission of the profession); 卷五 p. 207 (He adds that an analysis without such rent is not necessarily right, but one with it is necessarily wrong).
**Cases:** `2.8-09` Correcting Gordon on the open-sea fishery, he shows that rent is fully dissipated only at the margin and only with many identical fishers; `2.8-10` Priced fishing-boat licences and unions limiting membership show that a constraint is keeping rent from dissipating, as the check predicts; `4.3-16` Reworking Pigou's two roads, he shows the good road's rent is fully dissipated only when it is crowded enough to push cars onto a rent-free poor road, not at all when uncrowded, and only partly with a single road; drivers whose time is worth more still keep rent.
**Pitfalls:** Assuming rent dissipates in full whenever a resource is open to all, as Gordon did, when only the marginal user loses it all (卷二 p. 204). Taking the absence of undissipated rent as proof the analysis is right; the check only rules analyses out (卷二 p. 207, 卷五 p. 207).
**Alchian & Allen:** `profit-as-unanticipated-gain`. Loosely related: Alchian and Allen show competition eroding a dealer's spread so that no riskless gain persists; he turns that idea into a general test of any analysis and centres it on rent left at the margin rather than on profit. Crosswalk: DISSIPATION, RENT.
**李俊慧:** `L07.S1.P15` Li treats an apparent disequilibrium as a sign that a constraint, often a transaction cost, was left out, and notes that Cheung's undissipated-rent check does the same job with an observable quantity.
**Glossary:** 租值消散、租值、均衡

## M10 Count institution costs: 'waste' and 'inefficiency' mean a constraint, usually a transaction cost, was left out (交易費用，廣義地稱制度費用；浪費是漠視了局限)

He defines transaction costs widely as every cost that would not exist in a one-person world, and prefers the name 制度費用 (institution costs). They cannot be handled like a freight charge shifted on a diagram: a change in them usually changes contracts or institutions, and they must be learned by going into the real world, though ranking them ordinally between two situations is enough for a test. Under maximizing, Robinson cannot be inside his production frontier, and with every unavoidable constraint included society meets the Pareto condition too; so a finding of waste or inefficiency means a constraint was left out, and the Pareto condition becomes a tautology that is useful only as a prompt to look for the missing constraint.

**When:** When an analysis finds waste, inefficiency, market failure, irrationality or an arrangement that seems to lose money, or when transaction costs must enter an explanation.

1. Ask which costs here exist only because there is more than one person: measuring, policing, negotiating, defining rights, information.
2. If the analysis shows waste, ask which unavoidable constraint would make the arrangement the cheapest available and add it.
3. Rank the relevant transaction costs ordinally across two or more situations rather than trying to measure them in money.
4. Derive a two-point test from the ranking (where the cost is lower, the arrangement should be less used, or vice versa).
5. Remember a constraint omitted to explain one behaviour may be needed to explain the arrangement itself.

**Where he states it:** 卷二 p. 197 (He gives his wide 1969 definition: every cost absent from a one-person world is a transaction cost, which he finds misleading and prefers to call institution cost); 卷二 p. 194 (He lists the two difficulties of transaction costs: they cannot be added like transport costs because changes in them change contracts and institutions, and they must be investigated in the real world); 卷二 p. 199 (He argues transaction costs are measured once different observers would rank them the same way between two situations, so two-point ordinal tests suffice); 卷二 p. 214 (Using the buffet he concludes that waste appears only because a transaction cost was ignored, and that with all relevant constraints included waste cannot be computed, so a finding of waste is a cue to look for omitted constraints).
**Cases:** `2.8-17` The buffet's marginal cost exceeds diners' marginal value, yet the fixed charge saves measuring and billing costs; with those costs counted the Pareto condition holds, and dear foods should be rationed; `2.8-07` Good cinema seats are priced low so that they fill first and patrons guard them, saving monitoring costs; the test ranks monitoring costs ordinally between floors with separate entrances; `2.8-16` Robinson Crusoe cannot produce inside his possibility curve, so inefficiency has no meaning in a one-person world.
**Pitfalls:** Treating transaction costs like a transport cost or commission that merely shifts a curve (卷二 p. 194). Calling an outcome inefficient instead of asking which constraint makes it the cheapest option (卷二 p. 213, 卷二 p. 214). Assuming transaction costs to be zero; he may leave them out when unimportant but never assumes them away (卷五 p. 213).
**Alchian & Allen:** `marginal-analysis`. Rejected in part: Alchian and Allen call points inside the production boundary inefficient; he holds that under maximizing no chosen point can lie inside the true constraint, so inefficiency only signals a constraint left out. Crosswalk: COASE, DISSIPATION.
**李俊慧:** `L05.S4.P01` Li argues that waste and inefficiency in welfare economics come from overlooking transaction costs and contradict the self-interest postulate.
**Glossary:** 交易費用、制度費用、帕累托條件

## M11 Replace unobservables (shirking, opportunism, threats, risk, utility, game stories) with an observable cost or contract term (看不到則驗不着)

His motto is that what cannot be seen cannot be tested: a hypothesis needs at least two observable variables. Shirking (卸責), extortion, opportunism and game-theoretic intentions may well exist, but no observation can identify them, so hypotheses built on them cannot be wrong and explain nothing; he says this of his own 1969 use of shirking and of risk-sharing, which he dropped because risk could not be measured. Utility can also be dispensed with; the one unobservable he keeps is quantity demanded. The analyst should instead explain a change in contracts by an observable change in constraints, for example a cost that can be ranked across situations, and then explain behaviour from the contracts.

**When:** When an explanation rests on motives, incentives to cheat, bargaining power, hold-up, information asymmetry stories, risk attitudes, utility or a game.

1. Mark every variable in the explanation as observable or not.
2. For each unobservable, ask what observable cost or contract term would change if it mattered (monitoring staff, queues, contract clauses, who rents what).
3. Rewrite the hypothesis in those observables and rank the costs ordinally across cases.
4. Check the story's factual claims; a coherent hold-up story can still be contradicted by how the industry actually contracts.
5. Keep quantity demanded as the only permitted unobservable, handled as in M06.

**Where he states it:** 卷二 p. 192 (He says unobservable constraint changes are outside empirical science and that reasoning from game play, extortion or opportunism is storytelling, however logical); 卷四 p. 31 (Recounting the Guangxi trackers he says the trouble with shirking explanations is not that they are wrong but that they cannot be wrong, so they have no explanatory use); 卷四 p. 33 (He names two difficulties: shirking or extortion cannot be identified by observation, unlike queue length, and contract responses to transaction costs are too varied to guess; one must explain contract changes by observable constraint changes); 卷五 p. 209 (He traces game theory's revival to the unobservable shirking idea in his own 1969 paper, which he soon abandoned, and calls such unobservable terms useless).
**Cases:** `4.1-09` The Klein-Crawford-Alchian story that oil firms own pipelines but rent tankers to avoid hold-up was logical but false: majors owned tanker fleets and pipelines could be used through exchange contracts or rented; `4.1-08` Whether the man with the whip was hired by the trackers cannot be observed, so the shirking explanation cannot be tested either way; `4.1-01` He dropped risk-sharing as the explanation of share contracts because risk cannot be measured, turning instead to the observable fact that the harvest quantity is unknown in advance.
**Pitfalls:** Treating a logically tidy story about intentions as an explanation when nothing observable could refute it (卷二 p. 192, 卷四 p. 32). Adding unobservable variables beyond quantity demanded, such as utility, which make hypotheses too easy to rescue (卷五 p. 207, 卷五 p. 208).
**Alchian & Allen:** `hypothesis-testing-against-evidence`. Stricter: Alchian and Allen also set utility aside as unmeasurable and say theory concerns actions, not thought processes, but their account of teams still turns on shirking and its monitoring; he rejects such unobservable terms as untestable. Crosswalk: METHOD, FIRM, CONTRACT.
**Glossary:** 看不到則驗不着、卸責、功用

## M12 Read contracts and institutions as choices that constrain competition and cut transaction costs; find what is common, then explain the differences by constraints (從合約結構看約束競爭)

Competition must be constrained or rent dissipation would destroy people, and every way of constraining it (private property, rank, regulation, custom and religion) can be read as a contract, explicit or implicit, voluntary or forced. When different contracts give the same production result, as share, wage and fixed-rent contracts do, the question becomes why one is chosen, and the answer lies in transaction costs (which he later takes to include information costs, 訊息費用, in place of risk; for the firm, the cost of knowing prices). The firm is one contract replacing another, not the firm replacing the market. His working routine: first view the arrangements as variants of a piece-rate contract to see what they share, then add constraint differences to explain why they differ.

**When:** When the phenomenon is a contract form, an organisation, a custom, a ranking system or a regulation, or when two arrangements coexist for the same activity.

1. Restate the arrangement as a contract: who gives up which right to whom, on what terms, and what competition it restrains.
2. Check whether alternative contracts would give the same resource use if transaction costs were zero; if so, the choice among them is what needs explaining.
3. Reduce the alternatives to a common form (payment by measured output) to see what is the same.
4. Name the observable constraint (measurement cost, the cost of knowing prices or other information, enforcement) that differs across cases, and predict which contract appears where.
5. Do not ask whether the institution is good; ask why it is there.

**Where he states it:** 卷四 p. 131 (He holds that competition must be constrained, lists four rights structures that do it (assets, rank, regulation, custom or religion), and treats all of them as forms of contract); 卷四 p. 41 (He says rank-based rights cut rent dissipation where there is no private property, and that all constraints on competition (property, seniority, regulation, custom) can be viewed as contracts, which often shows more directly what may and may not be done); 卷二 p. 196 (He tells how finding that share, wage and fixed-rent contracts give the same output led him to ask why contracts differ, to see Coase's firm as a choice of contract, and to hold that one contract replaces another rather than the firm replacing the market); 卷五 p. 213 (Among his five departures from his teachers he lists stressing contract structure seen as constraints on competition, starting from the piece-rate contract to find sameness and adding constraint changes to explain differences).
**Cases:** `2.8-03` The three farm contracts with identical production effects posed the question of contract choice, which he then applied to the firm; `1.9-01` A lone peanut seller who joins a factory is viewed through piece rates as still selling his output to the manager, so it remains a product market; only time wages make the two markets look separate; `4.1-11` Back-door dealing and cadre ranking seen in Guangzhou in 1979 led him to read ranking as an arrangement that constrains competition and lowers dissipation where private property is absent, and China's reform as a move from rank to assets.
**Pitfalls:** Explaining a contract or the firm simply by 'transaction costs' without an observable variation, which is a tautology (卷二 p. 196). Entering both the property-rights constraint and the contract constraint it gives rise to, which counts the same constraint twice (卷四 p. 41).
**Alchian & Allen:** `property-rights-shape-competition`. Same root (Alchian's view that the rules deciding competition are property rights, which he credits at 卷四 p. 131), extended by him: every constraint on competition, rank and custom included, is a contract, and the choice among contracts is explained by observable transaction costs rather than by comparing how systems perform. Alchian and Allen also explain firm organisation, but through team production, shirking and a monitoring owner, which he rejects as resting on unobservables and reverses (not knowing prices causes shirking). Crosswalk: CONTRACT, FIRM, STATE.
**李俊慧:** `L14.S4.P04` Li restates Coase's firm-for-market substitution as factor contracts replacing product contracts and treats a choice of institution as a choice of contract.
**Glossary:** 合約選擇、約束競爭、件工合約

## M13 Ask who holds the use, income and transfer rights and how clearly they are defined; undefined income dissipates (收入權利的界定)

Property rights exist only with scarcity and competition among people, and he splits them into ownership (unimportant in economics), use, income and transfer rights. When part of an income, or of the right to use a resource, has no defined owner, competition dissipates it, and the two kinds of non-definition have the same dissipating effect though by different behaviour. The clearer the income right, the less dissipation: so rent (charged on a specified asset, avoidable by not renting, due regardless of profit) dissipates less than tax, and handing the undefined share to someone as a defined right would stop the dissipation.

**When:** Land, tenure, taxes and levies, state enterprises, price or share controls, commons, and any reform that changes who may use, earn from or sell an asset.

1. For the asset in question, say who holds the use right, the income right and the transfer right.
2. Find any part of the income or use that a rule has left without a clear owner.
3. Predict the dissipating response (more labour per acre, deteriorating assets, costlier contracts) and the arrangements that would define the right.
4. For a government charge, check the three marks of rent versus tax and predict less dissipation where it is rent-like.
5. Ask whether transfer is allowed; without it there is no market contract.

**Where he states it:** 卷四 p. 140 (He states the two conditions for property rights (scarcity and competition between people) and names the four rights); 卷四 p. 141 (He says ownership matters little in economics while the use right is what Coase's theorem and the commons are about, and that use can pass to others by contract through the transfer right); 卷四 p. 115 (From Taiwan's share cap he states that undefined use rights and undefined income rights dissipate rent alike, and gives a production theorem: as more land income is left unowned, labour per unit of land rises); 卷四 p. 116 (He gives three differences between rent and tax and concludes that rent defines the income right more clearly and so dissipates less).
**Cases:** `2.8-11` Taiwan's 1949 cap on the landlord's share left part of the crop without a clear owner and raised tenants' labour input, a partial dissipation; issuing shares to tenants instead would not have; `4.4-04` China's household contracting and the later value-added tax on land use are read as rent, not tax, because they attach to a specified asset and define the income right.
**Pitfalls:** Using taxation to redistribute income, which blurs income rights and dissipates rent (卷四 p. 119). Focusing on formal ownership rather than on who holds the use and income rights (卷四 p. 141, 卷四 p. 142).
**Alchian & Allen:** `property-rights-shape-competition`. Same family: both read competition and resource use through property rights, and both split private property into use, income and transfer rights (Alchian and Allen ch02.s02.p01). His version adds ownership as a fourth right only to dismiss it, holds that leaving even part of the income undefined dissipates rent just as undefined use does (the commons), and supplies the rent-versus-tax test of how clearly the income right is defined. Crosswalk: COASE, DISSIPATION, STATE.
**李俊慧:** `L23.S1.P10` Li calls the income right the core of private property and explains that infringing even part of it, as price control does, leaves an ownerless income that is dissipated; `L09.S3.P04` Li analyses price ceilings and floors as infringements of the seller's income right or transfer right.
**Glossary:** 產權、收入權、租與稅

## M14 Treat overhead as a rent fixed from below by market prices, and explain pricing arrangements as ways of earning it (上頭成本是租值，由市場釐定)

Once an investment is made, the outlay is history and not cost. What remains is direct cost (直接成本), which by his law of cost (成本定律) is whatever is paid according to measured output and is avoided by not producing, and overhead (上頭成本), which he recasts as a rent. Overhead is not allocated from the top down: the market sets each product's price, the margins over direct cost add up to the overhead rent, and entrants' need to make a like investment protects it; the seller takes what competition allows and aims at the largest total rent. Where resources stand idle, direct and marginal cost fall into a grey zone, so price differences between buyers (價格分歧) follow from idle resources plus information costs, not from differing elasticities; a busy seller may instead hold price down so that orders queue, since crowding (擠迫) makes direct cost definite and raises total rent.

**When:** Pricing puzzles: different prices for the same good, haggling, discounts with empty capacity, fixed charges plus usage fees, or a claim that a price must 'cover the plant'.

1. Split the firm's outlays into direct costs (paid by measured output, avoided by not producing) and sunk outlays; drop the latter.
2. Treat what each product earns above direct cost as a contribution to overhead rent set by competition, not by the seller's cost accounts.
3. Ask whether resources are idle; if so, direct and marginal cost are unclear: expect the seller to vary price to fill capacity, and add information costs to explain which buyers pay more.
4. If instead customers queue and price is not raised, read it as crowding chosen to make costs definite and maximise total rent, not as a price set too low.
5. Test with variation in idleness: as capacity fills (a queue, a full hotel, cancelled flights), price differences should shrink.

**Where he states it:** 卷二 p. 165 (He says overhead is a rent obtained by summing each product's market-set margin over direct cost, not a sum allocated first, and that a seller who claims to add plant cost into the price is not telling the truth); 卷二 p. 168 (He summarises that overhead must be viewed as rent determined from below by market prices and protected by entrants' costs, and that without it competition and pricing cannot be explained); 卷三 p. 216 (He offers idle resources plus information costs as the constraint change that explains price discrimination, without elasticities); 卷三 p. 194 (In his crowding theory he says an owner adjusts crowding through price: crowding removes the grey zone so that direct and marginal cost become definite, and up to a point raises the total rent on overhead, which is how full capacity should be defined).
**Cases:** `3.7-19` Wide airline discounts with empty seats and more frequent flight cancellations later, as discounts narrowed, support idle capacity as the cause of price differences; `3.6-11` A maker of brocade boxes keeps customers queueing and does not raise price when busy; crowding the workshop makes marginal cost definite and pushes the rent on plant, tools and name to its peak; `1.9-02` He finds the elasticity theory of price discrimination at odds with what he observed and replaces it with idle resources, which his field checks support; `2.6-09` A factory owner who says his plant cost must enter the quoted price is in fact charging what competition allows; the plant cost is history and the margin is rent.
**Pitfalls:** Allocating overhead to products by formula or treating the seller's plant cost as part of price (卷二 p. 164, 卷二 p. 165). Explaining price discrimination by unobservable elasticity differences (卷一 p. 237).
**Alchian & Allen:** `cost-as-forgone-alternative`. Partly shared and partly rejected: Alchian and Allen agree that past investment does not govern output once made and call the earnings of an existing plant a quasi-rent, but they explain price discrimination by differing elasticities and marginal revenues, which he rejects in favour of idle capacity plus information costs. Crosswalk: OVERHEAD, DISCRIM.
**李俊慧:** `L13.S3.P03` Li argues that producers seek to maximize overhead rent by holding down direct cost and raising revenue as far as competitors and potential entrants allow.
**Glossary:** 上頭成本、直接成本、成本定律、擠迫、價格分歧
