# Materials and methods

## Scope and relationship to the preserved research objectives

The title, abstract, Introduction (including the research question and objectives), and Related Work preceding this section are reproduced verbatim from the author-approved PR157 source. This methodological extension addresses the implementation and agricultural interpretation objectives within the same computational-scalability study. The observations reported here concern the 215-warehouse W network; they do not replace the preserved historical evidence for larger populations or establish new scalability results.

The academic MVP is not intended for operational deployment. It represents 146 existing warehouses and 69 candidate sites, 37 production origins, 27 domestic destinations, 10 export destinations, soybean and maize, and 60 monthly periods from January 2021 through December 2025. The W network routes grain through warehouses and permits warehouse-to-warehouse transfers. Existing OSRM distances, original workbooks and normalized inputs remain preserved. The v2 input derivation explicitly orders the monthly calendar and recomputes cumulative availability bounds, preventing future harvests from serving earlier demand. Historical v1 outcomes are diagnostic evidence and are excluded from the present comparisons.

## Deterministic and two-stage stochastic formulations

DET uses one realization of supply and demand. STO combines nine equally weighted supply-demand scenarios. Investment decisions are common to all scenarios; flows, inventories, unmet demand and capacity excesses are recourse decisions. The economic component $C_{econ}$ contains investment once and expected freight and storage charges. Scenario probabilities weight operating costs; they do not relax scenario-specific physical constraints.

Monthly inventory balances conserve grain by warehouse and product. Supply balances, domestic delivery plus unmet demand, export bounds, directed network incidence, investment bounds, and expansion/bulkification exclusions remain explicit. Let $C_w(X)=C^0_w+k_w+e_w$ denote physical static capacity. Candidate activity requires an opened site and positive installed capacity. A binary opening without installed capacity does not establish a functioning facility. Bulkification and emergency storage do not count as physical static investment in the daily-factor regime.

Four nonnegative quantities remain visible: unmet domestic demand $q^D$, static storage excess $q^K$, reception excess $q^R$, and shipping excess $q^H$. Summing products within each warehouse-period-scenario gives the constraints

$$I^s_{wt}\leq C_w(X)+q^{K,s}_{wt},\qquad
 F^{in,s}_{wt}\leq d_tR_w(X)+q^{R,s}_{wt},\qquad
 F^{out,s}_{wt}\leq d_tH_w(X)+q^{H,s}_{wt}.$$

Here $d_t=30$ is the frozen conversion from daily handling rates to a model period; it is not the actual calendar-day count. Candidate activation and availability-linked strengthening follow the implemented S1-M/I formulation. The strengthening is justified under the frozen cost, probability and investment assumptions, and the independent validator still checks actual physical capacity and activity. It must not be extrapolated silently to different coefficients or additional investment restrictions.

The scalar objective is

$$Z=C_{econ}+90{,}000\,E[Q_D]+45{,}000\,E[Q_K]+45{,}000\,E[Q_R]+45{,}000\,E[Q_H].$$

$Q_D,Q_R,Q_H$ are accumulated flow tonnes; $Q_K$ is accumulated tonne-period storage exposure. Their monetary charges can be added, but their physical quantities cannot be combined as if they had the same unit. Emergency variables diagnose penalized exceedances; they do not establish that emergency equipment is available. Avoiding one tonne of shortage saves BRL 90,000, whereas simultaneously adding one tonne of reception and shipping excess costs BRL 90,000 before freight or storage. The preferred adjustment therefore depends on the entire feasible investment and operating plan.

## Investment and policy controls

The reported investment sequence is $K\in\{1,2,3,4\}$. The factor multiplies candidate-capacity and existing-expansion ceilings once, without changing initial capacity, unit prices, penalty coefficients or bulkification ceilings. The installed capacity chosen by the optimizer is distinct from this opportunity to invest. Each mode stops at its first independently validated P0 reference satisfying all four zero-component criteria. Both observed sequences closed at $K_{ref}=4$.

Domestic policy beta applies separately to each product and scenario over the whole horizon:

$$\sum_{c,t}q^{D,s}_{cpt}\leq(1-\beta)\sum_{c,t}D^s_{cpt}.$$

Export policy alpha also applies separately by product and scenario:

$$\sum_{e,t}x^{export,s}_{ept}\leq\alpha\sum_{o,t}A^s_{opt}.$$

Beta is not a monthly or destination-specific service guarantee. Alpha uses exogenous supply as its denominator, without adding internal transfers. Original destination-period export bounds remain active. At fixed $K_{ref}=4$, P3/P4 set alpha to 0.60/0.50 with beta absent. The independent beta experiment tests the four combinations DET/STO and beta0.90/0.95 at K1, with alpha absent and emergencies allowed. This experiment asks for minimum K meeting a service floor, which is different from a P0 reference with no material excesses.

## Validation, computation and reuse

Original complete vectors and native receipts accompany each accepted return. Independent validation checks finiteness, coverage, balances, candidate activation, capacity, investment, policies, scenario probabilities and cost reconstruction. The frozen absolute and relative checks use $a=10^{-5}$ and $r=10^{-8}$; the accumulated nonnegative zero threshold is $a/(1-r)$. Four separate component sums must satisfy the reference criterion in every scenario; expected values cannot hide a material exceedance. Positive quantities are retained without cancellation or retrospective rounding. Installation counts require positive physical capacity above that resolution, separately from binary opening flags. Use counts require positive inbound flow, outbound flow or inventory exposure. The threshold expresses numerical resolution, not a minimum industrial plant size.

Gurobi14 native CPU computation uses the previously accepted configuration, including Method=-1, Threads=0 and an eight-hour native limit. Slurm allocation and solver threads are reported separately. The 192 GiB STO/K2 memory failure and its accepted 384 GiB retry remain separate attempts. Native status, incumbent, lower bound and relative gap qualify $Z$, not the economic component separately. Timeout or absence of a usable incumbent does not prove infeasibility. An incomplete archive transfer is not a solver failure.

For STO alpha50, the complete local reconstruction gives a minimum product/scenario service of 99.8090050108%, establishing both beta floors despite positive shortage. This supersedes the sufficient, conservative 99.724983% bound used before full product accounting. Neither value is the aggregate expected service, which remains 99.9764281981%.

A validated vector that satisfies an added policy can be reused with an explicitly transferred lower bound from the broader feasible set. Such reuse is not a new native solve, runtime or native status. P0/K4 vectors witness beta90/95; accepted alpha vectors with zero shortage also witness the corresponding combined policies. These records are counted once as unique vectors.

## Multivariate empirical efficiency and data collection

The primary coordinates are minimizing $C_{econ}$, maximizing aggregate domestic service $S_{dom}$, and minimizing the capacity penalty $C_{cap}=C_K+C_R+C_H$. STO service is expected deliveries divided by expected demand. Product/scenario service, especially its minimum, accompanies this aggregate. Static tonne-period exposure, reception and shipping tonnes remain separate physical descriptors.

Data collection uses accepted review reports and their source hashes, not a new optimization. A 16-vector observation table binds each coordinate to mode, profile, K, original gap and source review. Failed, incomplete and reused records do not create additional points. DET and STO are analyzed separately. Fixed-K panels and cross-K investment menus are labelled separately; pooling policies also changes admissible sets. A point outside a particular alpha policy cannot be claimed as a feasible dominating alternative within that policy.

Coordinate dominance requires no worse values in all three directions and a strict improvement in at least one. Local reconstruction now provides conservative intervals for every coordinate. For costs, the hull of original and reconstructed component values is expanded by the frozen absolute, relative and sparse-rounding budgets; component intervals are summed with outward rounding. Service uses exact sums of exported binary64 deliveries and demand, the hull with demand-minus-unmet service, and the sum of local domestic-balance tolerances divided by horizon demand. Equal STO probabilities cancel in this ratio. Robust dominance requires the worst coordinate of A to be no worse than the best of B, with a strict separation somewhere. Overlapping intervals remain unresolved. These are numerical reconstruction envelopes, not confidence intervals, bounds on separately optimal coordinates or intervals derived from native Z gaps. No arbitrary percentage of indifference is introduced.

The exhibits comprise a cost-service projection, companion capacity-penalty and physical-excess information, a parallel-coordinate view and a provenance table. Parallel coordinates use affine ranges of the observed values separately within each mode, with unmet share replacing service so that lower values consistently indicate the preferred direction. This display transformation imposes no utility weights. Only observed points are plotted; absent cases are not interpolated. The resulting empirical envelope is not a globally certified Pareto frontier from a multiobjective optimization.

# Results

## Preserved computational-scalability evidence

The approved MVP2 observations remain a separate historical cohort. Its nine warehouse-only observations met the prescribed 1% relative-gap target; the stochastic formulations grew from approximately 14.1 to 63.4 million variables between 215 and 500 facilities. The 500-facility observation reached a 0.21% gap in approximately 128 minutes of native optimization. In the common Pyomo h300 comparison, Gurobi met the target in all 15 runs and HiGHS did so in three one-thread runs. The final root-method experiment and all its censored outcomes remain documented in the original PR157 article and appendices. These values are not re-estimated or relabelled as chronological MVP3 results. They support the preserved computational research question; the following new cohort extends implementation and agricultural interpretation at 215 warehouses.

## Reference closure and policy observations

Eight accepted P0 vectors cover K1 through K4 in the two modes. Both first satisfactory observed references occur at K4, with 100% domestic service and four components zero within the frozen threshold in every scenario. Economic costs are BRL 383.453 billion for DET and BRL 388.747 billion for STO. Their penalized-objective gaps are 0.004216% and 0.003723%, respectively. STO/K3 provides 99.954192% aggregate service but retains shortage and static excess, so service close to 100% alone would not have closed the reference search.

| Case | K | Minimum product/scenario service | Aggregate service | Economic cost, billion BRL | Gap of Z, percent |
|---|---:|---:|---:|---:|---:|
| DET beta90 |1|90%|95.901504%|390.483608|0.0000834201|
| STO beta90 |1|90%|95.901504%|392.205292|0.0014171683|
| DET beta95 |1|95% under tolerance|97.950752%|395.399734|0.0018830868|
| STO beta95 |1|95%|97.950752%|397.506696|0.0013425900|

All four independent beta/K1 returns have accepted validation and complete vectors. Maize service is 100%; soybean service binds at the requested floor. K1 is therefore the smallest admissible integer meeting each requested service floor with emergencies permitted. No higher K is required to establish these minima.

This result uses substantial emergency capacity. Static excess for DET90/STO90 is 101.215053/101.563367 million tonne-period, and for DET95/STO95 it is 147.369326/147.530196 million tonne-period. Reception excess is 57.340372/67.429493 million tonnes at beta90 and 57.340372/67.429948 million tonnes at beta95. Shipping excess is 25.509260/30.633291 million tonnes at beta90 and 25.165107/30.275674 million tonnes at beta95. STO values are expectations. These witnesses do not establish adequacy of regular K1 capacity.

At K4, DET alpha60/50 retains 100% domestic service with economic costs BRL 402.332055/423.354976 billion and static excess 49.752374/773.267878 million tonne-period. STO alpha60 retains 100% service in all nine scenarios, costs BRL 404.892323 billion economically and has expected static excess 175.458544 million tonne-period. Its reception 13.3333 tonnes and shipping 282.9013 tonnes are positive and are not rounded to zero. The retransmitted STO alpha50 return is accepted: economic cost BRL 429.156412 billion, aggregate service 99.976428%, native gap 0.005138%, expected shortage 159,749.0305 tonnes and static excess 799.496175 million tonne-period. Reception excess is 13.3333 tonnes and shipping excess is 2,701.7228 tonnes. Shortage is positive in four scenarios; static excess is positive in all nine. This is a valid penalized policy outcome, not a P0 no-excess reference.

## Collected multivariate menu

The completed local synthesis contains 16 accepted unique vectors: eight P0, four beta/K1 and four alpha/K4. Eight combined-policy certificates cover P5-P8 in both modes without additional optimization. P5/P7 reuse P3 and P6/P8 reuse P4 at K4. All added policy rows pass separately by product/scenario. The original alpha-problem lower bound transfers because its feasible set contains the combined-policy set and the objective is unchanged. No new native time or status is assigned to these certificates.

A1 contains 160 product/scenario horizon accounts; A2 contains 9,600 chronological monthly accounts. Warehouse-to-warehouse flows cancel in global conservation and are not counted as final disposition. The largest absolute horizon mass residual is 0.0000793048621 tonnes and the largest aggregated monthly domestic-balance residual is 0.00000427410714 tonnes. These are retained numerical residuals; physical acceptance still refers to the original local-row validation. A3 exports monetary components and separate static tonne-period, reception, shipping and shortage quantities. A4 records all 3,440 warehouse decision rows, including unchanged sites, and expected use. No geographic location is inferred from warehouse codes.

The disposition accounts support a specific interpretation of the export restrictions. DET final stocks rise from 4.811400 million tonnes in P0/K4 to 25.628198 and 99.673822 million tonnes under alpha60 and alpha50; STO expected final stocks rise from 5.329417 to 32.820401 and 99.714063 million tonnes. All 69 candidate opening flags equal one, but DET/P0/K4 installs positive capacity at only 65 candidates. Four open flags have zero installed capacity and no activity. The other 15 vectors install positive capacity at all 69 candidates. At K4, the number of expanded existing sites with positive added capacity changes from 102 to 143/144 in DET and to 144/145 in STO under alpha60/50. These are changes in complete penalized plans, not separate investment optima. Large retained stocks and accumulated storage excess are distinct quantities.

Conservation provides a sharper explanation than visual association alone. For each product and scenario, the export ceiling and domestic-demand bound imply $I_T\geq\max\{0,I_0+(1-\alpha)A-D\}$, where $A$ and $D$ are horizon supply and domestic demand. Under alpha50, soybean alone has a final-stock lower bound of 99.673822 million tonnes in DET and the same expected bound in STO. The observed soybean stocks attain these bounds within numerical precision. STO's additional 0.040240 million tonnes of final maize inventory explains the difference between its total final stock and the soybean bound. Under alpha60, the expected soybean bound is 31.222040 million tonnes in STO, compared with 24.187018 million tonnes when computed at mean inputs. Taking a positive part scenario by scenario explains this difference; it is not a VSS estimate. All 40 alpha product/scenario rows support the bound. Free terminal inventory permits the accumulation but does not prescribe a terminal target.

A5 provides 12 conditional observed contrasts and 18 mode/policy menus in a common target set K4. Original K labels are preserved; lower-K plans remain feasible after increasing only candidate/expansion ceilings, but are not relabelled as new K4 solves. Every menu screens alpha and beta before comparing coordinates. Under the broad P0 target set, interval dominance certifies three dominated DET vectors and five dominated STO vectors. The remaining candidates include unresolved comparisons, especially equal-service vectors with overlapping service envelopes. Under alpha60, STO/P3 robustly dominates the observed STO/P4 vector, whereas under alpha50 P3 is inadmissible and therefore cannot dominate P4 within that policy. No scalar or finite observed menu establishes a global Pareto frontier.

For illustration, DET/P0/K4 has economic envelope [383.452648064, 383.452655733] billion BRL and service envelope [99.9999989952, 100.0000010048]%; STO/P4/K4 has [429.156407638, 429.156416221] billion BRL and [99.9764271933, 99.9764292029]%. Slight envelope extension above 100% is a numerical consistency allowance, not physical delivery beyond demand. The full coordinate intervals, policy screens, provenance and pairwise results accompany the account tables.

# Discussion

The reference and service-floor experiments answer different questions. The former locates the first observed no-material-excess reference; the latter demonstrates a minimum investment-opportunity factor under penalized capacity emergencies. Their K4 and K1 findings are compatible. The results should not be described as national operational capacity recommendations.

Raising beta90 to beta95 increases the economic component of the accepted incumbents by BRL 4.916126 billion in DET and BRL 5.301404 billion in STO. The penalized objective increases much more because static exposure also grows. These are component-wise observations from solutions minimizing Z, not separately optimized economic costs. Differences between DET and STO are not VSS or EVPI estimates.

The export-ceiling results show that full domestic service can coexist with large static excess. Restricting exports can retain grain in inventories rather than increase domestic demand that is already fully served. The completed A1-A5 accounts distinguish stock exposure, repeated handling, investment and exports before attributing a mechanism to policy. A vector that looks dominated in a pooled menu may still be relevant under a stricter export constraint that excludes its comparator. Stakeholder choice and feasible-set differences must accompany the geometry of the frontier.

This mechanism depends on the modeled boundary: all exogenous supply must enter the network, disposal is absent, and remaining grain may be held at the horizon end with the stated storage and excess charges. The large stocks therefore cannot be attributed solely to insufficient warehouse capacity or interpreted as a recommended strategic reserve. Testing disposal, procurement choice, an export incentive or a different terminal condition would change the scientific instance. Such alternatives are limitations and possible follow-up questions, not missing executions in this cohort.

Relative to the agricultural planning literature discussed above, the interpretation combines facility investment with storage and handling diagnostics rather than treating static tonnage as a complete service measure. Soybean and maize can exhibit different binding constraints under the same policy. In STO/alpha50 the observed positive domestic shortage belongs to maize, while soybean service remains complete and its terminal inventory reaches the conservation floor. The coefficients of the four penalties express the frozen experimental objective; they are not calibrated welfare prices or estimates of the social value of grain. Accordingly, the economic comparisons concern this model and input coverage, not a national benefit-cost appraisal.

The preserved research objectives remain distinct. The chronological MVP3 cohort supports SO1 through the native formulation and SO3 through the physical interpretation. SO2 continues to rely on the separately identified historical scalability evidence; this cohort supplies no new h300-h500 scalability result. For SO4, the retained human-supervised development and validation records document the role of AI assistance, without estimating productivity gains or treating generated prose as scientific evidence. This separation prevents agricultural sensitivity results from being presented as new computational speedup measurements.

Computational claims remain conditional on the recorded runs. The accepted STO/K2 retry demonstrates a memory requirement in that attempt, not an intrinsic universal memory threshold. Small native gaps certify the penalized scalar objective under stated tolerances, not individual efficiency coordinates or global multiobjective optimality. Further populations or experiments without emergencies would require a separate scientific design.

# Final considerations

The revised methodology provides native DET/STO models with chronological data, explicit activation and four separately interpretable penalty quantities. Both P0 reference sequences close at K4, while the four beta90/95 service-floor targets are already witnessed at K1 with emergency capacity allowed. The accepted original vectors support a reproducible 16-point multivariate menu and policy-vector reuse without redundant optimization.

Product/scenario and temporal/warehouse accounts and coordinate reconstruction intervals are complete for this cohort. The remaining work is coauthor interpretation, editorial review and selection of exhibits; additional geographic maps would require verified location joins. The current results do not establish a global Pareto frontier, VSS/EVPI, or readiness for operational implementation. They extend the implementation and interpretation components of the preserved research objectives without replacing the historical computational-scalability evidence.

# Appendix: MVP3 additions and evidence boundaries

## Core flow and investment rows

Let $O,W,C_D,C_E,P,T,S$ denote origins, warehouses, domestic destinations, export destinations, products, ordered months and scenarios. The retained directed arc sets admit origin-warehouse flows $f^{OW}$, warehouse-warehouse flows $f^{WW}$ and warehouse-customer flows $f^{WC}$. Missing arcs are excluded rather than assigned a zero distance. Flows, inventories and all four penalty quantities are nonnegative. For each applicable product, period and scenario,

$$\sum_w f^{OW,s}_{owpt}=A^s_{opt},$$

$$I^s_{wpt}=I^s_{wp,t-1}+\sum_o f^{OW,s}_{owpt}+\sum_v f^{WW,s}_{vwpt}
-\sum_c f^{WC,s}_{wcpt}-\sum_v f^{WW,s}_{wvpt},$$

$$\sum_w f^{WC,s}_{wcpt}+q^{D,s}_{cpt}=D^s_{cpt}\quad(c\in C_D),\qquad
\sum_w f^{WC,s}_{wept}\leq D^{E,s}_{ept}\quad(e\in C_E).$$

Initial stocks enter the first chronological month; final stocks are free and nonnegative. There is no domestic backlog, procurement choice, disposal variable or direct origin-customer flow in this cohort. Warehouse transfers cancel in the global mass account and contribute to both handling and transportation where applicable.

For a candidate $w$, the opening flag $y_w$ is binary and $0\leq k_w\leq K\bar{k}_w y_w$. Existing expansion and bulkification use binary flags $z_w,b_w$ and continuous amounts $0\leq e_w\leq K\bar e_w z_w$, $0\leq g_w\leq\bar g_w b_w$ on their eligible sets. On existing sites eligible for both, $z_w+b_w\leq1$. Undefined investment types have value zero. The candidate, expansion and bulkification decisions are common to all scenarios. In the frozen daily-factor regime,

$$C_w=C^0_w+k_w+e_w,\qquad
R_w=R^0_w+0.2(k_w+e_w)+g_w,\qquad
H_w=H^0_w+0.2(k_w+e_w)+g_w.$$

$C_w$ is in tonnes, whereas $R_w,H_w$ are daily handling rates converted with 30 days for each period. Summed product stocks, inbound handling and outbound handling obey the capacity inequalities in Methods. Bulkification changes handling but not physical static capacity in this regime. The original destination-period export limits remain alongside the horizon alpha policy.

## Availability links and their scope

The cumulative quantity $B_t^s=\sum_{w,p}I^0_{wp}+\sum_{\tau\leq t,o,p}A^s_{op\tau}$ does not depend on K. Each capacity excess $q^{j,s}_{wt}$, $j\in\{K,R,H\}$, is bounded by $B_t^s$ and by the opening/closure rules. At candidates,

$$q^{j,s}_{wt}\leq \frac{B_t^s}{\bar k_w}k_w.$$

Here $\bar k_w$ is the K1 reference ceiling, not the current scaled ceiling. Thus increasing K only relaxes the investment ceilings. When candidate capacity is zero these links close the excesses; the physical capacity rows then prevent activity. No industrial minimum capacity or emergency binary is introduced.

The links preserve an optimum of the frozen scalar objective under the stated assumptions, rather than every feasible circulation of the unrestricted historical formulation. Nonnegative cycle costs permit removal of contemporaneous warehouse-transfer cycles. Increasing candidate capacity within its ceiling costs BRL 1,250 per tonne, while one positive static excess in a scenario saves at least BRL 45,000/9 per tonne of capacity, or BRL $45,000\times6/9$ for reception or shipping. The argument requires the positive frozen penalties, equiprobable scenarios, 30-day factors, no adverse capacity side effect, and no investment budget preventing that increase. Changed coefficients or added restrictions require a new justification. Independent primal validation still checks the exported incumbent; native optimal status under tolerance does not prove exact saturation of every candidate.

## Terminal-stock lower bound

Summing the original balances gives $I_T=I_0+A-L-E$, with domestic deliveries $L\leq D$ and exports $E\leq\alpha A$. Therefore $I_T\geq\max\{0,I_0+(1-\alpha)A-D\}$. This derivation introduces no new constraint. Scenario probabilities weight the resulting STO account after the product/scenario bound is evaluated. In general the expectation of the positive part differs from its value at mean inputs, as the alpha60 soybean accounts demonstrate. This is an accounting explanation of the existing solutions, not an alternative stochastic-value experiment.

## Provenance and preserved material

The original PR157 source, approved PDF and Appendix A remain unchanged. The editorial derivative preserves every byte preceding Materials and methods. A source-preservation receipt records the original source hash, protected-prefix hash and approved PDF hash. Historical MVP2 results remain in their original sources rather than being silently reclassified as chronological MVP3 outcomes.

The machine-readable 16-case table records economic cost in BRL, aggregate service as a ratio, capacity penalty in BRL, native gap as a fraction and the exact review hash. Physical static excess is tonne-period; reception and shipping are tonnes. Reuse certificates retain original bounds and do not create new native observations. STO alpha50 transfer is resolved. Coordinate reconstruction intervals and the fully reconstructed minimum product service for that case are recorded separately from its earlier sufficient beta-feasibility bound.

Complementary material includes observed-only interactive cost-service/capacity and parallel-coordinate exhibits, product/scenario diagnostics, physical-excess accounts and full warehouse decision tables. Numerical envelopes remain machine-readable even where their visual widths are smaller than plotted markers. A descriptive dominated-point screen is distinct from robust interval dominance and from optimality within each policy's feasible set. No unseen point, continuous surface, interpolated heatmap or unperformed experiment is presented as a result.
