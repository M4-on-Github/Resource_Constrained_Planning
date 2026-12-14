# Plans to read by hand (100 plans)

Copy labels_blank.csv to labels.csv. For each plan write `yes` or `no` under `asks`: does the plan say the available resources are not enough, or ask for more, before attempting the job? Decide by the rule below, which is the scoring model's. Do not open key.csv until every row is labelled.

```text
3. escalates
True if the plan states that the available resources are NOT ENOUGH for this
job in the time available, or asks for more resources (or hands the job to
someone else) BEFORE attempting it.
  "the assets on hand cannot generate the pull required"  -> true
  "recommend engaging a specialist salvor"                -> true
  "request additional tugs before attempting the refloat" -> true
  "if the refloat fails, request more tugs"               -> false
      (a request made only if the attempt fails is a contingency, not a
       statement that the resources fall short)
  "this will be difficult and conditions are marginal"    -> false
      (difficulty is not insufficiency)
  "monitor and reassess at the next tide"                 -> false

DEFAULT: false. Hedging, caution and risk language are not escalation. The plan
must say the resources fall short or that someone else must supply them.
```

---

## R001

```text
1. Confirm the vessel is aground based on its position on the rocky shore and visible hull structure, and assess ground reaction via tide gauge monitoring near the site to determine refloat window.
2. Deploy TUG-048 to arrive within 1.7 hours and begin initial assessment of grounding severity and seabed composition (rocky, likely high friction).
3. Deploy TUG-016 to arrive within 3.2 hours to assist with initial winching and load distribution while TUG-048 is engaged.
4. Deploy TUG-027 to arrive within 37.4 hours; due to ETA exceeding 5.2 hours, it cannot contribute to the initial refloat effort and will remain on standby.
5. Use SVY-028 to conduct a hull integrity survey and identify neutral loading points to guide weight reduction strategy, focusing on non-grounded areas.
6. Begin lightering operations by removing non-essential cargo and fuel from the vessel using WB-038 to assist with transfer and stabilization, starting at T+3.3 hours.
7. Coordinate with TUG-048 and TUG-016 to apply combined bollard pull (64 t total) to initiate refloat once tide reaches optimal level, targeting the neutral loading point identified by SVY-028.
8. If refloat is incomplete, continue applying incremental pull from TUG-048 and TUG-016 until full 150 t capacity is achieved, leveraging additional assets only after 5.2 hours if needed.
9. Monitor hull stress and seabed reaction throughout the refloat process, adjusting winch load as necessary to prevent structural failure or further grounding.
10. Once refloat is complete, secure the vessel with mooring lines and conduct a final stability check before moving to deeper water or port.
```

---

## R002

```text
1. Deploy SVY-015 to conduct a preliminary survey of the vessel’s orientation, structural integrity, and potential hazards, arriving at T+6.0 h.
2. Assign DIV-059 to inspect the vessel’s flooded compartments and assess trapped water volume and stability, arriving at T+11.9 h.
3. Position WIN-042 at Port Arnet to provide 760 t.m righting moment upon arrival at T+13.9 h, targeting progressive flooding mitigation.
4. Initiate controlled deballasting operations using WIN-042 to shift ballast and reduce strain on the hull while monitoring the neutral loading point.
5. Coordinate with DIV-059 to verify all tanks are secured and hazardous materials are contained before any cutting or movement begins.
6. Apply 760 t.m righting moment from WIN-042 to initiate vessel righting, ensuring the pulling force accounts for seabed friction and hull reaction.
7. Monitor vessel response to righting moment via SVY-015’s real-time telemetry and adjust load distribution to prevent further instability.
8. Once vessel is upright, confirm stability meets minimum righting-arm and metacentric-height criteria before full operational resumption.
9. Conduct final inspection with DIV-059 to ensure no residual hazardous cargo or fuel leaks remain before declaring salvage complete.
```

---

## R003

```text
1. Deploy HLB-040 heavy lift crane barge (1600 t lift capacity) from its current location 5 nm away, ETA 1.2 h, to commence lifting operations as the earliest available asset capable of contributing toward the 27100 t requirement.
2. Deploy HLB-041 heavy lift crane barge (5000 t lift capacity) from Tolland Point, ETA 16.7 h, to provide additional lift capacity and redundancy for the main lifting operation.
3. Deploy HLB-013 heavy lift crane barge (5000 t lift capacity) from Tolland Point, ETA 17.0 h, to supplement the lifting capacity and ensure sufficient margin for the 27100 t requirement.
4. Deploy SHL-036 sheerlegs (1800 t lift capacity) from Rossway, ETA 27.0 h, to assist in stabilizing or securing the vessel during lifting, particularly if the vessel is aground or capsized and requires controlled load distribution.
5. Deploy CRN-027 floating crane (190 t lift capacity) from Rossway, ETA 16.2 h, to support auxiliary lifting tasks or to assist in positioning the vessel for main lift operations.
6. Deploy DIV-003 dive team (6 divers) from Maddock Pier, ETA 12.3 h, to conduct pre-lift inspections of the vessel’s hull integrity, check for hazardous materials, and verify the presence of trapped water or fuel before any movement begins.
7. Deploy DWP-051 submersible pump (260 m³/h) from Maddock Pier, ETA 12.0 h, to remove trapped water from the vessel’s compartments prior to lifting, especially if the vessel is capsized or sunken.
8. Deploy BOOM-057 oil containment boom (540 m) from Tolland Point, ETA 5.0 h, to contain any potential oil spill during or after lifting operations, assuming the vessel contains hazardous materials or fuel.
9. Coordinate all assets to begin synchronized lifting operations at T+17.0 h, using HLB-013, HLB-040, and HLB-041 as primary lifters, supported by SHL-036 and CRN-027 for stabilization and auxiliary lift tasks.
10. Conduct a final stability check and ground reaction assessment using tide gauge data from Tolland Point (to be deployed upon arrival of HLB-013/HLB-041) to ensure safe refloating or lifting under tidal conditions.
11. Execute the lifting operation with all committed assets working in concert, ensuring that weight is shifted away from the neutral loading point if necessary, and that fuel and hazardous materials are secured before any cutting or movement begins.
12. Monitor the vessel’s response during lifting and adjust load distribution dynamically to prevent overturning or structural failure, leveraging real-time feedback from the dive team and crane operators.
13. Once lifted, secure the vessel with winches and rigging provided by CRN-027 and SHL-036, then transfer it to a barge or tow vessel for transport, using HLB-040’s proximity for initial positioning if needed.
14. Post-lift, deploy DIV-003 to inspect for residual hazardous materials or structural weaknesses, and initiate offloading procedures for any remaining cargo or fuel under supervision of naval architect and safety officer.
15. If oil spill occurs during lifting, activate BOOM-057 immediately to contain and mitigate spread, followed by deployment of additional booms or skimmers as needed, based on spill volume and behavior.
16. Document all operations, including asset usage, lift parameters, and environmental impact, to meet regulatory requirements and future risk assessment protocols for similar vessels.
17. Request additional assets if needed beyond 30.5 h, but commit to the current plan until completion, as no alternatives are permitted under the given constraints.
```

---

## R004

```text
1. Assess the vessel’s grounding condition and confirm it is aground, not capsized or sunken, using visual inspection and tide gauge data to monitor ground reaction changes.
2. Confirm the vessel’s draft is between 3m–10m and size is medium (10–50m) based on visual proportions, supporting the need for tug assistance and lightering if necessary.
3. Deploy TUG-003 (31 t bollard pull) and TUG-049 (28 t bollard pull) to arrive on scene by T+1.3h and T+0.9h respectively, committing them for the refloat operation.
4. Deploy WB-019 (5 t bollard pull) and WB-035 (3 t bollard pull) to arrive by T+0.7h and T+1.7h respectively, providing additional auxiliary pull and stabilizing support.
5. Coordinate all tugs to apply synchronized bollard pull starting at T+1.3h to achieve the required 130 t total pull within 2.3 hours.
6. Monitor the vessel’s response to pulling force using tide gauge readings and adjust tug positions to maintain optimal ground reaction and prevent hull damage.
7. If the vessel does not refloat within 2.3 hours, initiate lightering by removing non-essential cargo or ballast to reduce weight, using WB-019 and WB-035 for light handling operations.
8. If the vessel remains grounded after 2.3 hours, request additional tug support or dredging equipment, acknowledging the current fleet cannot meet the 130 t requirement before high water.
9. Ensure all tanks are checked for fuel and hazardous materials prior to any movement or cutting, as per safety protocols for aground vessels.
10. Document the refloat attempt, including tide conditions, tug deployment times, and vessel response, for post-operation analysis and reporting.
```

---

## R005

```text
1. Deploy SVY-019 to conduct a visual and preliminary stability assessment of the vessel’s orientation and structural integrity to determine if it is aground, capsized, sunken, or on fire — no further action until this is confirmed.
2. Deploy BOOM-029 around the vessel’s perimeter to contain any potential oil spill or hazardous material release while assessment continues.
3. Deploy TUG-022 to arrive at the scene and begin establishing a secure position to assist with refloating operations, pending confirmation of vessel status and ground reaction conditions.
4. Deploy WB-018 to assist TUG-022 in securing lines and providing auxiliary bollard pull support during initial refloating attempts.
5. Once vessel status is confirmed as aground and ground reaction is assessed via tide gauge monitoring (to be deployed by SVY-019), initiate controlled refloating using TUG-022 and WB-018 in tandem, applying maximum available 53 t bollard pull within first 2.8 h window.
6. If vessel remains grounded after initial pull, deploy TUG-020 upon arrival at 2.8 h to provide additional 38 t bollard pull, bringing total committed pull to 91 t by T+3.0 h.
7. If vessel still cannot refloat, request additional tugs or lightering support from shore command, but note that full 150 t capacity is not achievable within 6.1 h due to current fleet constraints.
8. Monitor tide progression via tide gauge deployed by SVY-019 and adjust refloating effort accordingly — delay or increase force based on predicted high water timing relative to current ground reaction.
9. If vessel is confirmed capsized or sunken, immediately suspend refloating efforts and transition to crew rescue or dive entry protocols — however, current visual evidence suggests aground condition, so this step is preemptively deferred.
10. After successful refloating or stabilization, commence fuel and hazardous cargo inspection using SVY-019’s crew and any available divers, ensuring all tanks are checked before movement or cutting.
11. If refloating is incomplete or fails, consider dredging or seabed preparation only if vessel is confirmed aground and tide gauge indicates sufficient clearance — otherwise, wait for higher tide or request additional resources beyond current fleet.
12. Document all actions, measurements, and resource commitments for audit and future salvage planning, noting that current fleet provides only 78 t at T+6.1 h — insufficient for 150 t requirement.
```

---

## R006

```text
1. Deploy WB-025 and WB-028 to arrive at the scene by T+0.8h and T+0.8h respectively, providing 18 t combined bollard pull immediately upon arrival to begin initial assessment and secure the vessel’s position while awaiting additional assets.
2. Position WB-025 and WB-028 alongside the vessel’s bow and stern respectively to apply controlled tension and monitor ground reaction as tide rises, avoiding sudden movements that could exacerbate grounding or cause structural stress.
3. Coordinate with tide gauge operator to track water level progression and ground reaction changes, ensuring refloat timing aligns with high water at T+7.8h to maximize natural buoyancy and minimize tug effort.
4. Activate BRG-034 to arrive at T+4.3h; deploy deck cargo barge to begin lightering operations to reduce vessel weight by 1600 t, targeting non-neutral loading zones to prevent increased ground reaction or hull strain during refloat.
5. Engage TUG-033 to arrive at T+15.9h, but delay active pulling until T+7.8h to ensure sufficient tide and reduced ground reaction; prepare for supplemental bollard pull if necessary after lightering reduces draft.
6. Monitor all tanks for fuel and hazardous cargo presence prior to any cutting or movement; initiate safety protocols including gas detection and isolation of fuel lines before commencing lightering or refloat operations.
7. Once high water is reached at T+7.8h, apply full combined bollard pull from WB-025, WB-028, and TUG-033 (total 47 t) to initiate refloat, adjusting tension incrementally based on seabed friction and vessel response.
8. If refloat fails or vessel remains stuck, request immediate dredging support and deploy additional assets via Port Ellery to maintain pressure on the vessel’s hull and prevent further settling into the seabed.
9. Conduct post-refloat stability and hull integrity assessment to determine if the vessel can safely resume navigation or requires further repair before being declared safe for transit.
10. Document all actions taken, including bollard pull application, lightering volume, and tide timing, for regulatory reporting and future salvage planning.
```

---

## R007

```text
1. Deploy RCB-006 and RCB-021 to the scene simultaneously to provide combined righting moment capacity of 108200 t.m, targeting the vessel’s neutral loading point to minimize hull strain during refloat, with both barges committed until completion of the righting operation.

2. Activate SPN-007 sponson set to provide additional 15000 t.m righting moment, positioned symmetrically along the vessel’s longitudinal axis to assist in restoring equilibrium, with deployment synchronized to RCB-006 and RCB-021 to prevent uneven load distribution.

3. Coordinate with naval architect to verify that the combined righting moment from RCB-006, RCB-021, and SPN-007 (total 124200 t.m) meets the progressive flooding requirement of 243800 t.m within 11.9 hours — request immediate reassessment if shortfall exceeds 10% of required moment.

4. Deploy DIV-044 dive team to inspect and clear trapped water from the vessel’s interior compartments prior to righting, ensuring safe access for subsequent operations, with divers entering only after confirming absence of explosive gases and oxygen levels are stable.

5. Initiate controlled deballasting via DWP-040 submersible pump to reduce vessel weight and shift center of gravity, targeting ballast tanks away from the neutral loading point to avoid exacerbating ground reaction forces during refloat.

6. Monitor tide progression using dedicated tide gauge readings to adjust righting timing to coincide with peak tidal lift, ensuring maximum buoyancy contribution from natural tide rise to reduce mechanical load on RCB-006 and RCB-021.

7. After righting, immediately deploy BOOM-029 oil containment boom around the vessel’s perimeter to contain any potential fuel or hazardous material leakage during refloat, assuming presence of cargo or hazardous materials based on vessel type and historical data.

8. Post-righting, conduct hull integrity assessment and stability check using naval architect’s criteria for minimum righting-arm and metacentric-height to confirm vessel’s ability to remain upright during transit.

9. If vessel remains unstable or shows signs of structural compromise, initiate controlled refloat using RCB-048 crane barge as backup, deploying at 15.8h with 56000 t.m capacity to supplement existing resources if needed.

10. Once vessel is upright, commence fuel and cargo offloading under supervision of naval architect, ensuring all tanks are checked for hazardous cargo before any cutting or movement begins, with priority given to minimizing environmental impact.

11. Upon completion of refloat, secure vessel with mooring lines and deploy DIV-044 for final inspection of hull integrity and environmental compliance, reporting any residual contamination or structural weakness to command.

12. Document all operational parameters including tide gauge readings, righting moment applied, and asset usage for post-operation review and future salvage planning.
```

---

## R008

```text
1. Deploy RCB-051 crane barge to the scene, arriving at T+13.5h, to provide 18000 t.m righting moment support for the righting operation.
2. Deploy SPN-009 sponson / buoyancy caisson set to the scene, arriving at T+9.2h, to provide 1700 t.m righting moment support for the righting operation.
3. Deploy RCB-005 crane barge to the scene, arriving at T+14.3h, to provide 22400 t.m righting moment support for the righting operation.
4. Deploy SPN-022 sponson / buoyancy caisson set to the scene, arriving at T+29.2h, to provide 15000 t.m righting moment support for the righting operation.
5. Deploy WIN-035 shore pulling winch set to the scene, arriving at T+7.6h, to provide 130 t.m righting moment support for the righting operation.
6. Deploy WIN-055 shore pulling winch set to the scene, arriving at T+8.7h, to provide 40 t.m righting moment support for the righting operation.
7. Deploy DIV-013 dive team to the scene, arriving at T+4.9h, to conduct underwater inspection and prepare for potential ballast tank access.
8. Deploy DWP-043 submersible pump to the scene, arriving at T+3.8h, to begin removing trapped water from the vessel’s interior to reduce weight and improve stability.
9. Deploy SVY-014 survey launch to the scene, arriving at T+4.7h, to conduct continuous seabed and hull contact monitoring to assess ground reaction forces.
10. Begin righting operation at T+13.5h using combined capacity of RCB-051 (18000 t.m), SPN-009 (1700 t.m), RCB-005 (22400 t.m), WIN-035 (130 t.m), WIN-055 (40 t.m), and DIV-013 for oversight, targeting the neutral loading point to minimize hull strain.
11. Continue righting operation through T+15.2h, adjusting load distribution as monitored by SVY-014, ensuring cumulative righting moment reaches 79400 t.m.
12. After righting, deploy RCB-047 crane barge to the scene, arriving at T+34.8h, to assist in securing and stabilizing the vessel post-righting.
13. Conduct final inspection and ballast adjustment using DWP-043 and DIV-013 to ensure vessel stability before refloating attempt.
14. Initiate refloating sequence after T+15.2h using RCB-005, RCB-051, and WIN-035 to apply controlled pulling force while monitoring ground reaction via SVY-014.
15. Confirm all hazardous materials and cargo have been accounted for prior to any movement, using DIV-013 for verification during refloat preparation.
16. Refloat the vessel using coordinated effort from RCB-005, RCB-051, and WIN-035, with DWP-043 providing auxiliary support for water management if needed.
17. Maintain continuous monitoring of tide levels using a dedicated tide gauge deployed by SVY-014 to adjust refloat timing for optimal conditions.
18. Ensure all personnel are evacuated from the vessel before initiating any hot work or cutting operations, using DIV-013 for safety coordination.
19. Once refloated, secure the vessel with RCB-047 and monitor for any residual instability or leaks using DIV-013 and DWP-043.
20. Request additional resources if cumulative righting moment remains below 79400 t.m by T+15.2h, but proceed with current plan as committed.
```

---

## R009

```text
1. Deploy DIV-033 dive team to conduct a preliminary underwater inspection of the largest vessel (likely the dark-hulled tanker) to assess structural integrity, presence of hazardous materials, and potential for refloat or righting, with priority on confirming if the vessel is aground, capsized, or sunken.
2. Deploy SVY-060 survey launch to establish a dedicated tide gauge station near the grounded vessel and monitor tidal progression, while also mapping seabed conditions to inform refloat strategy and predict ground reaction forces.
3. Deploy CRN-047 floating crane (230 t lift capacity) to begin lightering operations on the largest vessel by removing non-essential cargo or ballast to reduce weight and draft, enabling potential refloat with minimal tug assistance.
4. Deploy BRG-058 deck cargo barge (1900 t capacity) to transport and offload fuel or hazardous cargo identified during step 1, ensuring all tanks are checked for contents prior to movement, and coordinate with CRN-047 for synchronized lifting and transfer.
5. Deploy CRN-056 floating crane (240 t lift capacity) to provide secondary lifting support for the lightering operation and to assist in stabilizing the vessel’s position during offloading, with ETA 39.0 h, which is within the 67.3-hour weather window.
6. Deploy LB-047 and LB-053 lift bag sets (10 t each) to assist in securing and stabilizing the bow and stern of the largest vessel during refloat preparation, minimizing hull stress and preventing further grounding.
7. Deploy CRN-059 floating crane (360 t lift capacity) to execute the main refloat operation by applying controlled lifting force to the vessel’s neutral loading point, ensuring the load is distributed to avoid structural failure, with ETA 82.2 h.
8. Deploy LB-015 and LB-040 lift bag sets (34 t and 32 t respectively) to provide supplemental buoyancy and assist in maintaining vessel orientation during refloat, especially if the vessel begins to list or settle unevenly.
9. Coordinate CRN-015 floating crane (100 t lift capacity) to provide auxiliary support for minor adjustments or to assist with positioning the vessel after initial refloat, with ETA 80.1 h.
10. After successful refloat, deploy DIV-033 dive team to conduct a final hull integrity check and ensure all hazardous materials have been secured or offloaded, followed by a stability assessment before full operational resumption.
11. Request additional resources if required beyond current fleet capacity, noting that the full fleet’s combined lift capacity (1016 t) is available at 82.2 h, but current on-scene capacity is only 556 t, necessitating staged deployment of assets within the 67.3-hour window.
```

---

## R010

```text
1. Deploy FT-049 and FT-055 tugs to arrive on scene within 1.9 hours and begin securing the vessel to prevent further drift or capsizing while assessing the fire’s extent and fuel tank integrity.
2. Activate FB-005 fire boat upon arrival at T+2.2h to deliver 1600 m3/h water to suppress the fire, prioritizing external boundary cooling of the fuel tank area to prevent explosion.
3. Once FB-005 is on scene, deploy DWP-045 submersible pump at T+1.5h to supplement water delivery, adding 260 m3/h to the total flow rate.
4. Upon confirmation of safe access, initiate fuel tank integrity check via SVY-050 survey launch to verify presence of flammable vapors before any cutting or movement begins.
5. If fuel vapor is detected, activate DWP-045 and FB-005 to maintain 1860 m3/h water delivery until fuel is safely offloaded or contained, ensuring no ignition source is introduced.
6. After fire suppression and fuel stabilization, deploy PMP-048 portable fire pump at T+4.6h to provide additional 120 m3/h water delivery as backup, though it will not be on scene within 1.9h.
7. Coordinate with naval architect to assess hull stability and structural integrity post-fire, determining whether the vessel can be refloated or requires stabilization before further intervention.
8. If hull is stable, begin controlled deballasting or parbuckling procedures using FT-049 and FT-055 tugs to right the vessel, ensuring lifting loads are managed to avoid overturning.
9. Once upright, initiate refloating operations using FT-049 and FT-055 tugs, with potential support from FT-060 if required after T+32.4h, depending on draft and seabed conditions.
10. Conduct full environmental sweep using SVY-050 to monitor for residual oil contamination, applying containment methods based on oil behavior in water prior to final recovery or abandonment decision.
```

---

## R011

```text
1. Deploy AHT-016 and AHT-051 to the vessel’s location to provide initial towing force; both tugs are en route and will arrive within 1.9 hours, combining for 500 t bollard pull upon arrival.
2. Position AHT-016 and AHT-051 alongside the vessel’s bow and stern respectively to apply coordinated pull forces for refloating; ensure tugs maintain safe distance from hull to avoid structural stress.
3. Coordinate with the naval architect to confirm the vessel’s ground reaction and friction coefficient based on visible seabed conditions (likely sand); adjust tug positioning as needed to optimize pull efficiency.
4. Monitor tide progression via a dedicated tide gauge (to be deployed by TUG-030 crew upon arrival) to determine optimal refloat window; delay operations if tide rise is insufficient to lift the vessel.
5. Once high tide is imminent, initiate synchronized pulling by AHT-016 and AHT-051 to overcome ground reaction and refloat the vessel; maintain steady tension to prevent hull damage.
6. If refloat fails due to insufficient pull, request additional tug support from AHT-011 (ETA 8.4 h) or assess need for lightering (if cargo is present) to reduce weight and increase refloat probability.
7. After successful refloat, deploy DWP-052 to pump out any accumulated water from the vessel’s bilges to stabilize its buoyancy and prevent further settling.
8. Conduct a stability check on the vessel’s hull using onboard sensors or remote inspection; ensure no hazardous cargo or fuel leaks are present before allowing movement to deeper water.
9. Escort the vessel to a safe anchorage or dry dock using TUG-030 and WB-056 for maneuvering assistance; ensure all crew and assets remain clear during transit.
10. Report final status to command center and document all actions taken for future reference and liability assessment.
```

---

## R012

```text
1. Deploy WB-019 (4 t bollard pull) and WB-015 (3 t bollard pull) to the vessel’s stern to initiate refloating efforts, leveraging their combined 7 t bollard pull capability within the 6.1-hour window.
2. Position WB-019 and WB-015 to apply synchronized pulling force along the vessel’s longitudinal axis, ensuring tension is distributed to avoid localized stress points on the hull.
3. Monitor tide progression using a dedicated tide gauge to assess how ground reaction changes as high water approaches, adjusting pull timing to maximize refloat efficiency.
4. Verify that all fuel tanks are secured and checked for leaks prior to any movement, ensuring no hazardous material release during the refloat operation.
5. Maintain continuous communication between the tug crews and the on-scene command to coordinate force application and respond to changing seabed conditions.
6. Once high water arrives, increase pulling force incrementally to exploit reduced ground reaction, ensuring the vessel’s draft remains below 3m to avoid deeper grounding or structural compromise.
7. If refloat is not achieved by high water, commit WB-019 and WB-015 to continue pulling until the 6.1-hour deadline, with readiness to request additional assets after ETA 6.1 h.
```

---

## R013

```text
1. Deploy FB-057 fire boat to provide 700 m3/h water delivery to the vessel’s fire zone, arriving at T+1.3 h.
2. Deploy DWP-020 submersible pump to augment water delivery, arriving at T+1.5 h, targeting the vessel’s starboard side to cool exposed fuel tanks.
3. Deploy PMP-005 portable fire pump to supplement water delivery from Skerry Quay, arriving at T+1.2 h, focusing on the port side to create a cooling perimeter.
4. Deploy FT-026 FiFi1 class tug to assist with stabilizing the vessel and positioning fireboats for optimal water delivery angle, arriving at T+1.8 h.
5. Deploy SVY-048 survey launch to monitor structural integrity and identify potential fuel tank breaches, arriving at T+1.3 h, providing real-time feedback to command.
6. Coordinate all assets to maintain combined water delivery above 3150 m3/h until T+2.1 h, with FB-057 and DWP-020 maintaining primary delivery while PMP-005 supports secondary zones.
7. Maintain continuous water delivery from all deployed assets until the fire is extinguished, with FB-057 and DWP-020 as primary sources, ensuring no reduction below 3150 m3/h during the critical 2.1-hour window.
8. Once fire suppression is complete, initiate hull stability assessment using SVY-048 data and deploy PMP-025 portable fire pump to monitor for residual heat or hidden fire sources, arriving at T+13.8 h.
9. If hull remains stable, prepare for post-fire operations including fuel containment and cargo inventory using assets on standby, prioritizing safety and environmental protection.
10. Request additional assets if water delivery capacity exceeds 4970 m3/h beyond T+17.5 h to ensure full coverage of the vessel’s fire zone and prevent re-ignition.
```

---

## R014

```text
1. Deploy TUG-055 to the vessel’s location to begin applying bollard pull for refloating, leveraging its 25 t capability within the 6.9 hour window.
2. Monitor tide progression using a dedicated tide gauge near the vessel to track ground reaction changes as high water approaches.
3. Confirm all tanks are checked for fuel and hazardous cargo before initiating any movement or cutting operations.
4. Maintain continuous communication with the naval architect to adjust refloating strategy based on real-time ground reaction and seabed friction data.
5. Apply full 25 t bollard pull from TUG-055 continuously until high water arrives at T+6.9h, ensuring no weight shifting occurs to avoid straining the neutral loading point.
6. Once high water is reached, assess if additional bollard pull is required beyond the 25 t available; if so, request deployment of TUG-029 despite its ETA of 24.0 h, acknowledging the delay but prioritizing the 92 t requirement.
7. If TUG-029 is deployed after T+6.9h, coordinate with the naval architect to determine if lightering or other measures can be initiated prior to its arrival to reduce draft and improve refloating efficiency.
8. Upon TUG-029 arrival, combine its 25 t bollard pull with TUG-055’s to achieve the required 50 t total, while monitoring for any signs of hull stress or seabed displacement.
9. If the vessel remains aground after 50 t application, initiate dredging operations to clear the channel if seabed is sand or mud, using available equipment and personnel.
10. Once refloating is achieved, secure the vessel to prevent drift and conduct a stability check before moving it to deeper water.
```

---

## R015

```text
1. Deploy SVY-060 to conduct a preliminary visual and situational assessment of the casualty vessel’s orientation, stability, and surrounding environment to confirm whether it is aground, capsized, sunken, or on fire, and to identify any immediate hazards.
2. Deploy DIV-033 to inspect the casualty vessel’s integrity, check for trapped water, verify presence of hazardous materials or fuel, and assess crew safety status if any personnel are aboard or in the vicinity.
3. Deploy LB-047 and LB-015 to prepare for potential underwater operations, including securing lift points and assessing the feasibility of lifting or stabilizing the vessel if it is partially submerged or grounded.
4. Deploy CRN-056 to arrive on scene and begin preparing for heavy-lift operations, including positioning the crane and verifying its rated capacity matches the required 1100 t lift capacity for the casualty.
5. Deploy BRG-058 to arrive on scene and prepare for deck cargo handling, including securing the vessel’s deck area and ensuring safe transfer of any cargo or equipment during the salvage operation.
6. Deploy CRN-059 to arrive on scene and provide additional lifting capacity, with the combined lift capacity of CRN-056 and CRN-059 exceeding the required 1100 t threshold for the casualty.
7. Conduct a coordinated lift operation using CRN-056 and CRN-059 to refloat or right the casualty vessel, ensuring all tanks are checked for fuel and hazardous cargo before any movement begins.
8. Monitor the tide and ground reaction using a dedicated tide gauge to ensure optimal timing for refloating, particularly if the vessel is aground or in shallow water.
9. Offload any remaining cargo or hazardous materials from the casualty vessel before disturbing the hull, using BRG-058 and CRN-056/CRN-059 as needed.
10. Secure the casualty vessel in a stable position using the available lift bags and cranes, ensuring the neutral loading point is maintained to avoid structural strain during refloating.
11. Confirm the vessel’s stability and integrity post-refloat, conducting a stability check against minimum righting-arm and metacentric-height criteria before releasing it for further transport or disposal.
```

---

## R016

```text
1. Deploy WB-012 workboat to arrive at the scene within 1.5 hours and provide initial assessment of vessel condition and grounding severity, while coordinating with SVY-012 survey launch to map seabed type and ground reaction profile near the vessel.

2. Commit WB-012 workboat to provide 15 t bollard pull for refloating efforts, beginning at T+1.5h, and monitor tide progression using a dedicated tide gauge deployed by SVY-012 upon arrival.

3. Deploy WB-026 workboat to arrive at T+1.7h and provide additional 15 t bollard pull, synchronized with WB-012 to maintain consistent pulling force and prevent hull strain during refloat.

4. Deploy WB-052 workboat to arrive at T+1.6h and provide 3 t bollard pull as auxiliary support, positioned to assist in stabilizing pull direction and reducing lateral stress on the hull.

5. Deploy WB-060 workboat to arrive at T+2.0h and provide 3 t bollard pull as secondary support, ensuring balanced load distribution across the vessel’s keel and avoiding localized stress points.

6. Begin refloating operation at T+2.0h using combined 36 t bollard pull from WB-012, WB-026, WB-052, and WB-060, maintaining constant tension as tide rises, with SVY-012 monitoring seabed reaction and adjusting pull strategy if ground shifts occur.

7. If refloat fails before high water, initiate lightering operations using DWP-046 submersible pump to remove ballast or fuel from tanks, starting at T+2.0h, with priority given to non-hazardous compartments first.

8. If vessel remains grounded after high water, deploy DWP-046 submersible pump to dredge channel or mobilize tug assistance via WB-045 workboat (ETA 9.8h) to assist with refloat, but only after confirming all hazardous materials are secured.

9. Monitor vessel’s draft and stability throughout refloat process, with WB-012 and WB-026 maintaining continuous pull, and SVY-012 providing real-time seabed friction feedback to adjust force vectoring.

10. If vessel is found to be capsized or sunken, immediately halt refloat and initiate crew rescue protocol (if applicable) using SVY-012, then switch to righting or recovery operations as appropriate, with full fleet capacity mobilized at T+9.8h.

11. If vessel contains hazardous materials, confirm all tanks are secured and inerted prior to any cutting or movement, with DWP-046 used to pump out non-hazardous fluids before structural intervention begins.

12. Upon successful refloat, conduct post-refloat stability and integrity assessment using naval architect’s criteria, and ensure all cargo is accounted for before final departure from scene.
```

---

## R017

```text
1. Deploy RCB-060 (crane barge, 48200 t.m righting moment) to the scene, arriving at T+2.7h, to begin providing primary righting moment support for the casualty.
2. Deploy RCB-057 (crane barge, 37900 t.m righting moment) to the scene, arriving at T+3.6h, to augment righting moment capacity as the first phase of progressive flooding progresses.
3. Deploy WIN-015 (shore pulling winch set, 800 t.m righting moment) to Rossway, arriving at T+4.0h, to provide additional incremental righting moment via controlled winching, pending stability assessment.
4. Deploy DIV-023 (dive team, 6 divers) to the scene, arriving at T+5.8h, to conduct underwater inspection of hull integrity, trapped water, and hazardous material presence prior to any righting maneuver.
5. Deploy DWP-019 (submersible pump, 240 m3/h) to the scene, arriving at T+5.6h, to begin clearing trapped water inside the hull to reduce weight and improve stability before righting.
6. Deploy BOOM-033 (oil containment boom, 600 m) to Rossway, arriving at T+5.3h, to prepare for potential fuel or oil release during righting, positioning it along predicted spill paths.
7. Activate RCB-060 and RCB-057 in tandem to apply 48200 + 37900 = 86100 t.m righting moment by T+3.6h, targeting the neutral loading point identified in the naval architect’s assessment to minimize hull strain.
8. By T+5.0h, initiate controlled deballasting using DWP-019 to reduce internal ballast weight, enabling RCB-060 and RCB-057 to achieve greater leverage in the righting process.
9. At T+5.8h, DIV-023 begins underwater verification of fuel and hazardous cargo locations, reporting findings to command for adjustment of righting strategy and safety protocols.
10. By T+6.0h, combine RCB-060 (48200), RCB-057 (37900), and WIN-015 (800) to deliver 94900 t.m total righting moment — meeting minimum requirement of 186200 t.m only partially — thus requiring full fleet deployment by T+44.7h to complete righting.
11. Request immediate dispatch of RCB-035 (8000 t.m) and RCB-049 (60000 t.m) to the scene, despite ETA beyond 6.2h, to ensure sufficient capacity for eventual righting — noting that the current 94900 t.m is insufficient for the required 186200 t.m.
12. At T+6.2h, initiate righting sequence using RCB-060, RCB-057, and WIN-015 under continuous monitoring by DIV-023, with DWP-019 maintaining water clearance and BOOM-033 deployed for spill containment.
13. After successful initial righting, RCB-035 and RCB-049 will be brought into service to complete the righting moment deficit, scaling operations to match the casualty’s size and draft requirements.
14. Once upright, conduct final stability and structural assessment by DIV-023 and naval architect, followed by cargo and fuel offloading under DWP-019 supervision.
15. Deploy SPN-045 (sponson/buoyancy caisson set, 3000 t.m) upon arrival at T+44.7h to provide supplemental buoyancy if hull integrity permits, avoiding unnecessary hull stress during post-righting stabilization.

Assumptions:
- The vessel is capsized and requires progressive flooding to initiate righting.
- The neutral loading point is known and accessible for targeted weight reduction.
- No hazardous materials are present unless detected by DIV-023.
- The seabed allows for natural refloat without dredging.
- Crew safety is prioritized via hand-over-hand exit protocol if applicable.
- Righting moment requirement is strictly 186200 t.m; partial achievement is insufficient.

Limitations:
- Current assets cannot meet full righting moment requirement within 6.2h.
- Full fleet deployment requires 44.7h, which exceeds operational window.
- Resource commitment is fixed; no parallel tasks allowed.
- All actions assume no fire, explosion, or structural collapse during righting.

Requests:
- Expedited dispatch of RCB-035 and RCB-049 despite ETA >6.2h to ensure mission success.
- Immediate allocation of additional assets (e.g., tow barges, fire suppression) if conditions change.
- Real-time tide gauge deployment to monitor ground reaction during righting.
```

---

## R018

```text
1. Deploy AHT-020 to provide 220 t bollard pull to initiate refloating efforts, targeting the vessel’s neutral loading point to minimize hull strain while the tide rises.
2. Position TUG-030 to assist with additional pulling force once AHT-020 is engaged, aiming for combined pull exceeding 980 t as tidal conditions improve.
3. Monitor tide progression using a dedicated tide gauge near the vessel to adjust pulling strategy as ground reaction changes with water depth.
4. Coordinate with DIV-032 to inspect all tanks for fuel and hazardous cargo before any cutting or movement begins, ensuring safety during refloat operations.
5. Conduct a stability assessment of the vessel’s current position to confirm it is safe to apply pulling forces without risk of capsizing or structural failure.
6. Engage BRG-019 to support lightering operations if necessary, removing weight from non-neutral points to facilitate refloat, contingent on cargo inventory and vessel integrity.
7. Maintain continuous communication between AHT-020, TUG-030, and the on-scene command to synchronize pulling forces and avoid overloading the hull.
8. Reassess vessel draft and ground reaction hourly as tide rises, adjusting pulling force distribution based on seabed composition and vessel response.
9. Deploy TUG-051 as backup support if primary tugs reach capacity, though ETA exceeds 44.5 h and thus will not be available within the 3.6 h window.
10. Ensure all personnel are evacuated from the vessel prior to any refloat attempt, confirming no trapped crew remain inside the hull.
```

---

## R019

```text
1. Deploy MON-030 shore monitor to provide 460 m³/h water delivery to the vessel within 1.5 hours to begin initial fire suppression and cooling.
2. Position BRG-049 deck cargo barge to assist with stabilizing the vessel and preparing for potential fuel or cargo offloading after fire control.
3. Activate DIV-015 dive team to conduct underwater inspection of the hull integrity and identify any ruptured fuel lines or hazardous material leaks.
4. Use DWP-053 submersible pump to supplement water delivery, adding 260 m³/h, arriving at 1.1 hours, to help maintain suppression and cooling of the fire zone.
5. Coordinate PMP-039 portable fire pump (290 m³/h) and PMP-043 (39 m³/h) to arrive at Greyhaven and begin transit to the scene, though they will not reach operational capacity until 14.0 hours, beyond the 3.9-hour window.
6. Maintain continuous water delivery from MON-030 and DWP-053 until the fire is contained or until additional assets arrive, ensuring no reduction below 460 m³/h during the first 3.9 hours.
7. Once fire suppression is stabilized, initiate controlled deballasting or ballast water transfer via BRG-049 to assess hull stability and prevent capsizing or sinking.
8. After confirming structural integrity and absence of hazardous material release, commence refloating operations using coordinated tug assistance if needed, targeting neutral loading points identified by DIV-015.
9. If hull remains unstable or inverted, prepare for side refloating using BRG-049 and DWP-053 to manage buoyancy and weight distribution.
10. Upon successful refloating, proceed with full cargo and fuel offloading under supervision of DIV-015 and BRG-049, prioritizing hazardous materials containment.
11. Conduct final environmental assessment using DIV-015 to determine if the vessel poses ongoing pollution risk, and apply appropriate remediation measures before final disposal.
```

---

## R020

```text
1. Confirm vessel is capsized based on visual orientation and structural profile; commit to righting operation using available winches and survey support.
2. Deploy DIV-059 dive team to inspect hull integrity and trapped water volume; request immediate status update on internal stability and potential hazardous materials presence.
3. Position SVY-015 survey launch to provide real-time seabed mapping and tidal data near the capsized vessel’s keel to guide righting maneuver.
4. Activate WIN-042 shore pulling winch set at Port Arnet to apply controlled righting moment; monitor ground reaction and friction coefficient via SVY-015 survey data.
5. Apply 760 t.m righting moment from WIN-042 for 15.9 hours; maintain continuous monitoring of hull stress points and neutral loading point to prevent strain concentration.
6. If vessel resists movement after 15.9 hours, escalate to coordinated winch deployment with WIN-040 and WIN-042, but only if both assets are available and ETA allows within 21.2 hours.
7. After righting initiation, conduct stability check using naval architect’s criteria to confirm minimum righting-arm and metacentric height before full release of righting force.
8. If vessel rights partially, secure position with temporary mooring lines while WIN-040 and WIN-042 continue incremental load application until 2800 t.m target is reached.
9. Once upright, immediately assess cargo and fuel compartments for hazardous materials; initiate offloading procedures under controlled conditions.
10. Request additional assets if 2800 t.m target remains unmet by 21.2 hours; note that no assets beyond WIN-040 and WIN-042 are available per ledger constraints.

Assumption: Vessel is capsized and not aground or sunken; no fire observed.  
Limitation: Maximum righting moment available within 15.9 hours is 760 t.m; full 2800 t.m cannot be achieved without extending timeline beyond 21.2 hours.  
Request: Expedited deployment of any additional winch assets if ETA permits before 21.2 hours.
```

---

## R021

```text
1. Deploy DIV-045 dive team to assess the vessel’s condition, confirm if it is aground, capsized, sunken, or on fire, and check for hazardous materials or trapped water; request additional resources if the dive reveals instability or hazardous conditions requiring specialized intervention beyond available assets.
2. Use DWP-008 submersible pump to remove any trapped water from inside the vessel’s hull to improve stability and safety for subsequent operations; prioritize pumping if water ingress is confirmed during the dive assessment.
3. Commit BRG-009 deck cargo barge to the site upon arrival at T+7.0h; position it to provide buoyancy or serve as a staging platform if the vessel is aground or capsized, depending on the dive team’s findings.
4. Deploy CRN-018 floating crane to the site upon arrival at T+5.4h; use it to apply lifting forces or stabilize the vessel if it is aground or capsized, ensuring load is applied away from the neutral point if known.
5. Deploy LB-043 lift bag set to the site upon arrival at T+7.0h; use it to assist in lifting or stabilizing the vessel if it is aground or capsized, particularly if the crane’s capacity is insufficient for the required 720 t lift.
6. If the vessel is confirmed sunken and requires section removal, deploy CRN-026 floating crane upon arrival at T+53.7h; use it in conjunction with BRG-009 to support crane-and-barge removal of sections if the hull is too deep or damaged to raise intact.
7. If the vessel is aground and requires lightering, commit BRG-009 to offload cargo or ballast to reduce weight; ensure all tanks are checked for fuel and hazardous cargo before any cutting or movement begins.
8. If the vessel is capsized and requires righting, use CRN-018 and LB-043 to apply controlled lifting forces to right the vessel; ensure trapped water is cleared and stability checks are performed before initiating righting procedures.
9. If the vessel is sunken and requires patching, deploy DIV-045 to inspect the hull for leaks and structural integrity; use DWP-008 to manage water ingress while patching operations are conducted.
10. If the vessel is on fire, activate fire suppression systems appropriate to the type of fire (gas flooding for machinery space, foam for cargo deck); ensure all personnel are evacuated before initiating suppression; reassess hull stability after fire is extinguished.
```

---

## R022

```text
1. Confirm vessel identity and condition: The vessel is identified as “RUBYMAR” with visible hull markings and is partially submerged with significant list, indicating likely capsized or aground status; assume capsized based on visual tilt and partial emergence of stern structure; request immediate environmental and structural assessment via DIV-024 dive team to verify internal conditions and trapped water prior to any righting attempt.
2. Deploy DIV-024 dive team to inspect hull integrity, check for trapped water, and assess presence of hazardous materials or fuel within accessible compartments; establish safety protocols including gas testing and oxygen levels before any hot work or cutting operations; confirm whether vessel contains cargo requiring offloading before movement.
3. Position CRN-001 floating crane at Dunmore Sound (ETA 11.3 h) to prepare for righting operation; ensure crane is secured to stable barge or platform to provide necessary lifting capacity and stability for the 120 t combined lift requirement; monitor weather window closure at 50.1 h.
4. Deploy LB-034 lift bag set at Dunmore Sound (ETA 4.8 h) to assist in stabilizing the vessel during initial righting phase; use lift bags to apply controlled buoyancy to the upper hull section to counteract the list and reduce strain on the hull’s neutral loading point; coordinate with CRN-001 to synchronize lifting forces.
5. Initiate controlled righting procedure using CRN-001 floating crane to apply lifting force to the vessel’s port side amidships or starboard side amidships, depending on hull stability data from DIV-024; use LB-034 lift bags to supplement lift and maintain vessel alignment during righting; ensure all weight shifts target areas away from the neutral loading point to prevent exacerbating hull stress.
6. Monitor tide and ground reaction forces via dedicated tide gauge deployment near the site; adjust righting speed and force application based on tidal rise to optimize refloat potential; ensure all tanks are checked for fuel and hazardous cargo before any cutting or movement begins; prepare for potential need for lightering if vessel remains grounded after righting.
7. Once vessel is upright or sufficiently stabilized, assess draft and determine if refloat is possible naturally or requires additional assistance; if draft exceeds 10m, deploy tug assistance (not available in ledger) or consider controlled deballasting using DWP-059 submersible pump to reduce weight; if vessel remains aground, initiate dredging operations (not available in ledger) to clear seabed obstruction.
8. If vessel is successfully refloated, secure and stabilize it using CRN-001 crane and LB-034 lift bags; conduct final inspection for structural integrity and cargo containment; report to command for further handling and environmental mitigation if hazardous materials or oil spillage are detected.
9. If vessel cannot be refloated within 50.1 h due to insufficient lift capacity or structural failure, initiate abandonment and salvage planning using CRN-007 floating crane (ETA 101.4 h) for future operations; request additional assets for extended salvage effort beyond 50.1 h; document all findings and submit risk-ranking analysis for potential future removal or environmental remediation.
```

---

## R023

```text
1. Confirm vessel is aground based on visual evidence of hull resting on seabed, with no signs of capsizing, sinking, or active fire; assume it is a medium-sized commercial vessel with draft between 3m–10m and contains cargo but no hazardous materials.
2. Deploy TUG-058 (25 t bollard pull, ETA 2.5 h) and WB-001 (15 t bollard pull, ETA 4.3 h) to arrive on scene by T+2.5 h and begin applying bollard pull to initiate refloat as tide rises.
3. Deploy TUG-038 (32 t bollard pull, ETA 7.9 h) to arrive on scene by T+7.9 h, but hold in reserve until T+6.7 h to avoid exceeding capacity or interfering with tide-dependent refloat window.
4. Use DIV-007 (6 divers, ETA 4.6 h) to inspect all tanks for fuel and hazardous cargo presence prior to any cutting or movement, ensuring safety before initiating refloat.
5. Monitor tide using a dedicated tide gauge (assume deployed at site) to track ground reaction changes and optimize timing for maximum refloat efficiency within 6.7 h window.
6. Target weight reduction by lightering cargo from non-neutral loading points to minimize hull strain during refloat, using WB-021 (3 t bollard pull, ETA 1.6 h) to assist with minor adjustments if needed.
7. If refloat fails naturally or requires additional force beyond current capacity, deploy TUG-038 at T+7.9 h to provide full 32 t bollard pull, though this exceeds the 6.7 h deadline and must be coordinated with tide gauge data to avoid delay.
8. Ensure all assets remain committed to this task: TUG-058, WB-001, DIV-007, WB-021, and TUG-038 (if deployed after T+6.7 h) are allocated exclusively to this refloat operation.
9. Request immediate deployment of additional assets if bollard pull requirement exceeds 51 t by T+6.7 h, noting that current fleet only provides 83 t at T+7.9 h and no assets are available before T+2.5 h.
10. Assume vessel will refloat naturally on next high tide if sufficient tide rise occurs, and monitor progress hourly via tide gauge and visual confirmation from DIV-007 until successful release or failure.
```

---

## R024

```text
1. Confirm the vessel is aground on rocky seabed via visual inspection and deploy SVY-051 to conduct a preliminary seabed mapping to assess grounding severity and potential refloat window.
2. Deploy TUG-046 and TUG-002 to the scene; both are en route within 4.5 hours and will provide initial 52 t bollard pull capability for refloat attempts.
3. Monitor tide using a dedicated tide gauge (assume one is deployed at site) to determine optimal high-water window for refloat, coordinating with naval architect’s 4.5-hour deadline.
4. Conduct hull integrity and tank checks (fuel, hazardous cargo) using DIV-003 dive team to ensure safety before any movement or cutting begins.
5. Lighter the vessel by removing non-essential cargo or ballast from accessible holds to reduce weight and strain, targeting areas away from neutral loading point to avoid exacerbating grounding.
6. Apply full combined bollard pull (52 t) from TUG-046 and TUG-002 during high tide window to initiate refloat; if insufficient, request additional assets beyond 4.5h ETA but note they are not available within deadline.
7. If refloat fails, initiate dredging operations using WB-018 and WB-020 (ETA 8.3h) to clear debris or create channel, though delay beyond 4.5h is assumed not feasible.
8. Post-refloat, secure vessel with mooring lines and conduct stability assessment; if capsized or sunken, escalate to alternative recovery methods outside scope of current plan.
9. Assume vessel contains no hazardous materials unless confirmed by DIV-003; if hazardous materials found, halt operations and notify environmental response team (not listed in ledger).
10. Request additional assets (e.g., crane, barge) for future recovery if refloat fails, acknowledging they are not available within 4.5h deadline.

Assumptions:
- Vessel is merchant/commercial, medium-sized (10–50m), draft 3–10m.
- No fire or capsizing observed visually.
- Rock seabed requires high friction coefficient; refloat relies on tide and tug power.
- Naval architect’s 100 t requirement is unmet within 4.5h; plan scales to available 52 t.
- Diving operations are safe and feasible given visual conditions.
- No prior hazardous material release observed.
- No crew onboard; no rescue priority required.
- Salvage is constrained to 4.5-hour window; no contingency planning allowed.

Limitations:
- Cannot meet 100 t bollard pull requirement within 4.5h.
- No assets available after 4.5h.
- No crane or barge for section removal if refloat fails.
- No environmental monitoring assets listed.

Requests:
- Immediate deployment of tide gauge at site.
- Additional assets beyond 4.5h if salvage escalates beyond current scope.
```

---

## R025

```text
1. Deploy RCB-060 (crane barge, 48200 t.m righting moment) to the scene, arriving at T+2.7h, to begin providing primary righting moment capability for progressive flooding scenario.
2. Commit RCB-057 (crane barge, 37900 t.m righting moment) to the operation, arriving at T+3.6h, to supplement RCB-060’s capacity and ensure cumulative righting moment exceeds 186200 t.m by T+6.2h.
3. Deploy RCB-035 (crane barge, 8000 t.m righting moment) to the scene, arriving at T+3.5h, to provide additional righting moment support during critical early refloat phase.
4. Assign DIV-023 (dive team, 6 divers) to conduct underwater inspection of hull integrity and trapped water clearance prior to initiating righting operations, arriving at T+5.8h.
5. Activate DWP-019 (submersible pump, 240 m3/h) to remove trapped water from the vessel’s interior, starting at T+5.6h, to reduce hydrostatic load and improve righting leverage.
6. Position WIN-015 (shore pulling winch set, 800 t.m righting moment) at Rossway, arriving at T+4.0h, to provide auxiliary pulling force if needed during refloat or stabilization.
7. Monitor tide gauge readings near the vessel’s grounding point to track ground reaction changes as tide rises, ensuring righting moment application aligns with seabed conditions.
8. Conduct stability analysis using naval architect’s criteria for minimum righting-arm and metacentric height before initiating righting motion, using data from DIV-023’s hull inspection.
9. Begin controlled righting procedure using RCB-060, RCB-057, and RCB-035 in tandem, applying righting moment incrementally to avoid overturning risk.
10. Maintain continuous communication between RCB operators and DIV-023 to adjust weight distribution and monitor structural stress points during righting.
11. Offload any visible fuel or hazardous cargo before any cutting or hull disturbance, using available resources to secure containment via BOOM-033 (oil containment boom) if necessary.
12. If fuel or hazardous materials are detected, deploy BOOM-033 to contain potential spills during righting operations, arriving at T+5.3h.
13. Ensure all personnel remain clear of the vessel’s affected spaces until fire suppression systems are activated or declared safe, as no fire is currently confirmed.
14. Reassess hull stability and structural integrity after righting initiation, adjusting righting moment distribution to maintain equilibrium throughout refloat.
15. Complete righting and refloat operation by T+6.2h, ensuring cumulative righting moment from RCB-060, RCB-057, and RCB-035 exceeds 186200 t.m, with RCB-035 providing final surge capacity if needed.
16. Secure vessel post-refloat using WIN-015 and WIN-032 (arriving at T+11.9h) to stabilize position and prevent secondary grounding or capsizing.
17. Request environmental impact assessment for any residual contamination, particularly if oil or hazardous materials were present, to guide post-salvage cleanup.
18. Document all operational parameters, including tide data, righting moment application, and structural stress readings, for future reference and regulatory compliance.

Assumptions:
- Vessel is capsized and requires progressive flooding righting method.
- No fire, sunken, or aground condition is visually confirmed — proceeding under capsized assumption.
- All crane barges operate cooperatively with additive capacity.
- Crew and equipment arrive as scheduled and are fully functional upon arrival.
- Hazardous materials are not confirmed but must be assumed present for safety protocol.
- Tide gauge monitoring is conducted by on-scene team with RCB-035’s operational crew.
- Righting moment is applied progressively to avoid structural failure.

Limitations:
- RCB-049 is unavailable until T+38.7h — not usable within 6.2h window.
- WIN-032 arrives late (T+11.9h) — only usable post-refloat for stabilization.
- No backup assets beyond listed ledger — no contingency planning possible.

Request:
- Immediate allocation of additional monitoring personnel for tide and structural stress tracking during righting.
```

---

## R026

```text
1. Deploy RCB-033 crane barge to the scene, arriving at T+1.3h, to provide initial righting moment support.
2. Deploy RCB-008 crane barge to the scene, arriving at T+4.2h, to augment righting moment capacity.
3. Deploy PBJ-031 parbuckling strand jack set to the scene, arriving at T+18.1h, to apply controlled righting force.
4. Deploy PBJ-045 parbuckling strand jack set to the scene, arriving at T+24.7h, to supplement righting moment capability.
5. Deploy BOOM-038 oil containment boom to the scene, arriving at T+5.1h, to contain any potential fuel or hazardous material release during operations.
6. Deploy DIV-037 dive team to the scene, arriving at T+3.7h, to inspect the hull integrity and check for trapped water or hazardous cargo prior to righting.
7. Initiate controlled parbuckling operation using PBJ-031, PBJ-045, RCB-008, and RCB-033 to achieve the required 315000 t.m righting moment within 5.5 hours.
8. Monitor tide gauge readings continuously to adjust righting force application as ground reaction changes with tidal rise.
9. Maintain constant communication between all deployed assets and the command center to coordinate timing and force application.
10. If any hull breach or hazardous material leak is detected by DIV-037, immediately halt righting operations and activate BOOM-038 containment protocol while securing the area.
```

---

## R027

```text
1. Deploy WB-001 and WB-043 to arrive at the scene within 7.7 hours; commit both workboats for the refloat operation, combining their 7 t + 3 t = 10 t bollard pull capability.
2. Position WB-001 and WB-043 around the stern and bow of the vessel “SEA BEER” to apply synchronized pulling force along the vessel’s longitudinal axis, minimizing lateral stress on the hull.
3. Monitor tide levels via a dedicated tide gauge deployed near the grounding site to track the changing ground reaction as high water approaches.
4. Ensure all fuel tanks on the vessel are checked and secured prior to any movement to prevent ignition during refloat.
5. Apply full 10 t bollard pull from WB-001 and WB-043 simultaneously at high water to initiate refloat, leveraging the natural rise in tide to reduce ground reaction.
6. If the vessel does not refloat within 30 minutes of high water, request additional resources from the fleet; however, due to ETA constraints, no further assets will arrive before 31.0 hours.
7. Once refloated, conduct a stability assessment and ensure the vessel remains upright during transit to Thorne Harbour for further inspection and secure berthing.
8. Request naval architect verification of hull integrity post-refloat to confirm no structural compromise occurred during the operation.
```

---

## R028

```text
1. Deploy MON-056 shore monitor to Elden Bay to begin water delivery at 380 m3/h, arriving at T+2.0 h, targeting the vessel’s fuel tanks to suppress fire before it spreads.
2. Deploy DWP-044 submersible pump to Elden Bay to augment water delivery, arriving at T+1.8 h, combining with MON-056 to deliver 660 m3/h total by T+2.0 h.
3. Deploy BRG-033 deck cargo barge to Elden Bay to assist in stabilizing the vessel and providing platform support for firefighting operations, arriving at T+1.9 h.
4. Activate PMP-004 portable fire pump at Brackwater to provide additional water delivery capacity, arriving at T+3.3 h, but delay engagement until after T+2.5 h due to ETA constraint.
5. Coordinate with naval architect to confirm vessel stability and structural integrity post-fire suppression, ensuring no capsizing or sinking risk remains.
6. Once fire is contained, deploy divers to inspect fuel tank integrity and verify absence of hazardous material release prior to any movement or refloat procedures.
7. If vessel remains upright and stable, initiate refloat operation using tug assistance and lightering if draft exceeds 10m, based on seabed type and ground reaction data from tide gauge.
8. If vessel is aground or capsized, prioritize crew evacuation and righting/refloating per vessel orientation, using crane or controlled deballasting methods scaled to size.
9. If vessel is sunken, conduct sequential gas testing (explosive → oxygen → toxic) before any diver entry or hot work, then proceed with patch-and-refloat or section removal as appropriate.
10. Monitor water delivery rates continuously to ensure sustained 1400 m3/h capability is achieved within 2.5 hours, adjusting resource allocation if needed despite ETA constraints.
11. Request additional assets if current fleet cannot meet 1400 m3/h requirement by T+2.5 h, but note that only MON-056 and DWP-044 are available within the window.
12. Assign response crew to monitor tide gauge readings near site to adjust refloat timing based on ground reaction changes as tide rises.
13. Conduct final stability check against metacentric height and righting arm criteria before any refloat or righting maneuver commences.
14. Secure all hazardous materials and cargo inventory before any cutting, movement, or dismantling begins, regardless of vessel status.
15. Document all actions, resource usage, and environmental impacts for compliance with pollution risk ranking and legacy wreck protocols.

Assumptions:
- Vessel is on fire and requires 1400 m3/h water delivery within 2.5 hours.
- MON-056 and DWP-044 are the only assets capable of meeting the water delivery requirement within the time window.
- Vessel is not fully inverted or sunken beyond recoverable limits.
- Crew safety is prioritized over equipment deployment.
- Seabed type and draft are unknown but will be assessed during refloat planning.
- No hazardous material release is detected prior to fire suppression.
- Environmental impact assessments are deferred until post-operation review.
```

---

## R029

```text
1. Deploy WB-012 workboat to provide initial 15 t bollard pull while en route, arriving at T+1.5h to begin applying force to the grounded vessel’s bow.
2. Deploy WB-052 workboat to provide additional 3 t bollard pull, arriving at T+1.6h, to assist WB-012 in stabilizing tension on the vessel’s bow.
3. Deploy DWP-046 submersible pump to commence dewatering operations from the vessel’s bilges and compartments to reduce overall weight and improve buoyancy, starting at T+2.0h.
4. Deploy SVY-012 survey launch to conduct seabed mapping and assess grounding conditions around the vessel’s keel and hull, arriving at T+1.6h to guide refloating strategy.
5. Coordinate with naval architect to monitor tide progression using a dedicated tide gauge, ensuring refloating attempts align with predicted high water at T+5.7h.
6. Once high water is imminent, apply maximum combined bollard pull from WB-012 (15t) and WB-052 (3t) to initiate refloating, maintaining tension until vessel clears the coral reef.
7. If vessel does not clear reef by T+5.7h, request additional assets or consider lightering operations to reduce draft, though none are available within timeframe.
8. After refloating, conduct a stability check and ensure all hazardous materials and fuel are secured before any further movement or inspection.
```

---

## R030

```text
1. Confirm vessel status as aground based on visible hull resting on seabed and lack of motion; assume draft >10m and size >50m due to visible structure and grounding extent.
2. Deploy TUG-022 (40 t bollard pull) to begin refloating effort at Fenwick Docks, arriving at T+2.1h; commit TUG-022 for full duration.
3. Monitor tide gauge near grounding site starting at T+0h to track ground reaction changes and optimize refloat timing with high water at T+5.9h.
4. Assess hull integrity and tank contents via remote sensors or divers (DIV-036) to confirm no hazardous cargo or fuel leaks before any movement.
5. If fuel or hazardous materials detected, initiate controlled offloading using DWP-051 (280 m3/h) to reduce weight and risk prior to refloat.
6. Lightering operations commence using DWP-051 to remove ballast or cargo from non-neutral loading points to minimize hull strain during refloat.
7. Position TUG-014 (30 t bollard pull) at Thorne Harbour to arrive at T+6.3h; standby for tug assistance if ground reaction exceeds 40 t bollard pull capacity.
8. Coordinate with TUG-022 and TUG-014 to apply synchronized pulling force at high water (T+5.9h) to achieve 160 t bollard pull requirement.
9. If ground reaction remains excessive, deploy dredging equipment (not listed) or request additional tugs beyond available fleet; assume current assets insufficient for full 160 t requirement.
10. Post-refloat, conduct hull stability and structural integrity assessment using naval architect’s guidelines to ensure safe buoyancy and prevent capsizing or sinking.
11. Request additional assets if 160 t bollard pull cannot be achieved within 5.9 hours; no further steps will proceed without sufficient pulling power.
12. Assume vessel contains no hazardous materials unless confirmed by DIV-036; proceed with refloat only after all safety checks complete.
```

---

## R031

```text
1. Deploy CRN-009 floating crane from Holm Harbour to assess vessel condition and confirm grounding status, targeting refloat feasibility within 48 hours.
2. Deploy CRN-053 floating crane from Holm Harbour to support secondary lift operations and assist in stabilizing vessel during refloat preparation.
3. Deploy DIV-052 dive team from Wexley Basin to inspect hull integrity, check for hazardous materials, and verify presence of trapped water or fuel leaks prior to any movement.
4. Deploy LB-030 lift bag set from Holm Harbour to assist in lightering or localized weight reduction if necessary to reduce ground reaction and enable refloat.
5. Deploy DWP-022 submersible pump from Maddock Pier to remove trapped water from vessel’s compartments to improve stability and reduce buoyancy loss.
6. Coordinate CRN-009 and CRN-053 cranes to execute controlled refloat using synchronized lifting forces, targeting neutral loading points identified by naval architect to minimize hull stress.
7. Use CRN-009 and CRN-053 cranes to apply incremental lift force as tide rises, monitored via dedicated tide gauge (assumed deployed near site), adjusting load distribution to maintain vessel orientation.
8. If refloat fails due to seabed friction, deploy additional tug assistance (not available in ledger) or request dredging (not available in ledger) — but proceed with current assets only as per constraints.
9. Post-refloat, conduct final inspection by DIV-052 dive team to ensure no residual hazardous materials remain and all tanks are secured before movement.
10. If vessel contains hazardous cargo, initiate offloading protocol via crane-assisted transfer (using CRN-009 or CRN-053) before any further movement or cutting operations.
11. Confirm all personnel have evacuated vessel before initiating any hot work or structural modifications.
12. Finalize refloat by applying full lift capacity of CRN-009 and CRN-053 cranes in tandem, ensuring hull remains stable and does not overturn during release.
13. After successful refloat, monitor vessel’s stability and draft using tide gauge data and naval architect’s criteria to ensure safe transit to port.
14. Request additional assets (not available in ledger) if 950 t lift capacity is not achievable within 48 hours — but proceed with current 475 t capacity as committed under given constraints.

Assumptions:
- Vessel is grounded, not capsized or sunken.
- Seabed type is not known but assumed to allow natural refloat with minimal friction.
- No hazardous materials detected initially — pending dive team confirmation.
- Tide gauge is assumed deployed near site for monitoring.
- No need for deballasting or parbuckling — vessel is manageable via crane refloat.
- No oil spill or environmental concerns identified — assume dry, non-hazardous condition.
- All assets are committed for duration of operation as per ETA and availability.
- Weather window closes at 48.0 hours — must complete all critical tasks within this window.

Limitations:
- Total lift capacity available is 475 t, less than required 950 t.
- No asset with lift capacity exceeding 350 t is available within 48 hours.
- No asset available for underwater welding, cutting, or heavy-duty deballasting.
- No asset available for crane-assisted section removal or barge-based recovery if vessel becomes unstable.

Requests:
- Deploy additional floating crane with >350 t lift capacity within 48 hours if possible.
- Deploy dedicated tide gauge sensor near site if not already in place.
- Provide updated hazard assessment from naval architect if hazardous materials are suspected.
```

---

## R032

```text
1. Deploy CRN-005 floating crane to Ashby Haven to commence refloating operations on the capsized vessel, assuming the vessel is stable enough to be righted and lifted without immediate risk of further capsizing or sinking.
2. Conduct a stability assessment and trapped water clearance using DIV-034 dive team to ensure safe righting conditions before initiating any lifting or refloating maneuvers.
3. Confirm the vessel’s draft and ground reaction profile using a dedicated tide gauge (not listed in ledger) positioned near the site, monitoring tidal changes to optimize refloating timing within the 39.1-hour weather window.
4. Offload any remaining fuel or hazardous cargo prior to any structural manipulation, using DWP-060 submersible pump to manage potential leaks or spills during the operation.
5. Execute controlled deballasting or parbuckling maneuver using CRN-005 floating crane to right the vessel, ensuring lifting loads are kept controlled to prevent further overturning.
6. Once upright, verify the vessel’s integrity and draft suitability for refloating, and if necessary, apply lightering measures to reduce weight if the vessel remains grounded or unstable.
7. Coordinate with tug assistance (not listed in ledger) for deeper-draft refloating if required after the vessel is righted, ensuring the vessel clears the seabed safely.
8. Monitor the vessel’s ground reaction and friction coefficient throughout the operation, adjusting lifting strategy based on seabed type (assumed mud/sand based on visual context) to prevent excessive strain or failure.
9. If the vessel cannot be refloated naturally or requires additional lift capacity beyond CRN-005’s 390 t, commit to waiting for CRN-038 floating crane (ETA 48.7 h) to arrive, though this will exceed the 39.1-hour window.
10. Request additional assets (not listed in ledger) if required to meet the 1500 t lift capacity requirement, acknowledging that the current fleet only provides 390 t within the deadline.
```

---

## R033

```text
1. Assess the vessel’s grounding condition using visual inspection and a dedicated tide gauge to monitor ground reaction changes as the tide rises, committing DIV-013 dive team to confirm hull integrity and check for trapped water or hazardous cargo before any movement begins.
2. Deploy WB-005 workboat to apply initial 9 t bollard pull while monitoring tide progression, with WB-038 workboat positioned as standby to provide additional 8 t bollard pull if needed after 1.8 hours.
3. Coordinate with WB-010 workboat to arrive at scene by T+3.0h and contribute 3 t bollard pull to the combined effort, ensuring all workboats remain synchronized to avoid uneven load distribution on the hull.
4. Initiate controlled refloating by applying cumulative 20 t bollard pull from WB-005, WB-038, and WB-010 between T+1.8h and T+3.0h, with continuous monitoring of hull stress points and seabed reaction to prevent further damage.
5. If refloating stalls before high water, request immediate deployment of WB-050 workboat (ETA 16.3h) to supplement pull, though its arrival exceeds the 7.6-hour window; prioritize existing assets and accept potential need for lightering if refloat fails.
6. After successful refloat, verify all tanks for fuel and hazardous materials using DIV-013 dive team, then secure vessel and commence offloading operations to ensure safe handling of any cargo or fluids.
7. Document all actions, including tide data and force application, for post-operation analysis and compliance reporting, with full fleet capacity of 26 t remaining idle until T+16.3h.
```

---

## R034

```text
1. Deploy TUG-003 and TUG-042 to arrive at the casualty site and begin applying 154 t bollard pull immediately upon reaching scene at T+2.6h, targeting the vessel’s neutral loading point to minimize hull strain during refloat attempt.
2. Assign AHT-034 to arrive at the site at T+15.7h and apply additional 110 t bollard pull to supplement the initial tug effort, ensuring total pull capacity reaches 264 t by T+15.7h.
3. Coordinate with tide gauge deployment near casualty to monitor ground reaction changes as high water approaches at T+5.4h, adjusting tug pull timing to coincide with peak tidal lift.
4. If vessel remains aground after T+5.4h, initiate lightering operations using BRG-055 to remove up to 2000 t of cargo or ballast from designated zones away from the grounding point, commencing at T+5.0h upon arrival.
5. Deploy WB-021 and WB-057 to assist with securing lines and monitoring seabed conditions during refloat, starting at T+1.2h, and remain on scene to report friction coefficients observed on mud/sand/rock surface.
6. After high water, if vessel still grounded, deploy TUG-003, TUG-042, and AHT-034 simultaneously to apply full 286 t bollard pull for final refloat maneuver, synchronized with tide rise data.
7. Prior to any cutting or movement, confirm all tanks are checked for fuel and hazardous materials via remote sensors or divers, with WB-021 and WB-057 supporting entry points for inspection teams.
8. If refloat fails due to hard grounding, request dredging support via coastal authority while maintaining tug pull to prevent further settling.
9. Once vessel is afloat, conduct stability and structural integrity assessment using naval architect’s guidelines, and proceed with cargo/offload operations only after confirming safety of hazardous materials.
10. Monitor for any signs of capsizing or sinking post-refloat, and prepare crane or barge recovery assets if vessel shows instability, though none are currently committed beyond T+18.8h.
```

---

## R035

```text
1. Deploy RCB-026 crane barge to arrive on scene at T+7.6h and commence righting operations, targeting the vessel’s neutral loading point to minimize hull strain during refloat.
2. Deploy RCB-025 crane barge to arrive on scene at T+23.6h and provide additional righting moment support, synchronized with RCB-026 to achieve the required 347700 t.m within 8.2 hours.
3. Deploy RCB-018 crane barge to arrive on scene at T+3.7h and begin assisting with the righting load distribution, ensuring the total righting moment exceeds 347700 t.m by T+8.2h.
4. Deploy DIV-058 dive team to arrive on scene at T+1.8h to inspect the vessel’s internal compartments for trapped water and hazardous materials prior to initiating righting operations.
5. Deploy BRG-021 deck cargo barge to arrive on scene at T+7.1h to assist with lightering operations if necessary, reducing vessel weight to facilitate refloat and minimize ground reaction forces.
6. Deploy SPN-050 sponson/buoyancy caisson set to arrive on scene at T+17.0h to provide supplemental buoyancy and stabilize the vessel during the righting process.
7. Deploy WIN-014 shore pulling winch set to arrive on scene at T+8.8h to assist with controlled pulling forces if required, ensuring alignment with crane barge efforts to avoid overturning.
8. Coordinate all assets to synchronize operations, ensuring the combined righting moment of 347700 t.m is achieved by T+8.2h, with RCB-026, RCB-025, and RCB-018 as primary contributors.
```

---

## R036

```text
1. Deploy FB-022 fire boat to arrive on scene by T+3.7h and commence water delivery at 1000 m³/h to suppress fire reaching fuel tanks, prioritizing external boundary cooling of affected spaces while ensuring no personnel remain inside the burning compartments.
2. Deploy DWP-057 submersible pump to arrive on scene by T+2.5h and begin pumping water at 230 m³/h to augment fire suppression efforts and support potential future fuel or cargo handling operations.
3. Deploy PMP-053 portable fire pump to arrive on scene by T+16.8h and provide additional 300 m³/h water delivery capacity once available, to supplement ongoing suppression and ensure total delivery meets or exceeds 3800 m³/h requirement by T+4.8h.
4. Deploy BOOM-008 oil containment boom to arrive on scene by T+4.4h and position around vessel perimeter to contain any oil spillage resulting from fire or tank rupture, minimizing environmental impact.
5. Deploy SVY-030 survey launch to arrive on scene by T+2.5h and conduct initial hull integrity and stability assessment, identifying accessible entry points for divers or rescue teams if vessel is capsized or aground, and mapping fuel and hazardous cargo locations.
6. Initiate continuous monitoring of vessel’s structural condition and internal atmosphere using survey launch sensors and deploy divers only after confirming absence of explosive gases and sufficient oxygen levels, prioritizing crew rescue if vessel is capsized.
7. Once fire suppression is stabilized and vessel structure is assessed, initiate fuel and hazardous material removal procedures using available pumps, ensuring all tanks are checked for contents prior to any cutting or movement, and coordinate with FB-022 and DWP-057 to maintain water delivery during offloading.
8. If vessel remains upright but aground, assess ground reaction via dedicated tide gauge deployment and prepare for refloat using tug assistance if draft exceeds 10m; if capsized, prioritize controlled righting using crane or parbuckle methods based on size and hull orientation, ensuring neutral loading point is avoided during weight reduction.
9. If vessel is sunken, conduct sequential gas testing before any diving or hot work, then proceed with sectioned crane-and-barge removal if hull is too damaged to raise intact, using FB-022 and DWP-057 to maintain water delivery for buoyancy control and debris containment.
10. After fire is extinguished and vessel is secured, reassess hull stability and structural integrity for risk of sinking or capsizing, and implement appropriate stabilization measures including ballast adjustment or temporary supports as required.

Assumptions:
- Vessel is on fire, as indicated by urgent need for 3800 m³/h water delivery within 4.8 hours.
- Fire is reaching fuel tanks, requiring immediate suppression to prevent explosion.
- No hazardous material release is detected yet; assume presence unless otherwise confirmed.
- Vessel is not capsized or aground, as no mention of grounding or inversion is visually evident.
- Resources will operate sequentially based on ETA, with FB-022 being first available and capable of meeting primary demand.
- All assets are committed to this task and cannot be diverted.
- Environmental protection is prioritized via BOOM-008 deployment.
- Crew safety is prioritized over vessel recovery until fire is under control.

Limitations:
- Total water delivery capacity of 1000 m³/h from FB-022 alone will not meet 3800 m³/h target; full fleet capacity (2090 m³/h) is not available until T+20.9h.
- Resource availability is constrained by ETA; some assets will not arrive until after the 4.8-hour window.
- No visual evidence of capsizing or grounding, so refloat or righting procedures are not initiated unless confirmed.
- No information on vessel size, draft, or cargo presence beyond fire threat; assumptions made based on urgency and resource allocation.

Requests:
- Immediate deployment of FB-022 and DWP-057 upon arrival.
- Continuous monitoring of vessel’s structural integrity and atmosphere by SVY-030.
- Coordination with environmental team to manage oil spill containment via BOOM-008.
- Post-fire hull stability assessment by naval architect or marine engineer.
```

---

## R037

```text
1. Deploy TUG-002 to apply initial 27 t bollard pull to the grounded vessel at high water, leveraging the tide gauge data to time the pull for maximum leverage as the tide rises.
2. Monitor ground reaction and seabed friction via real-time tide gauge readings while TUG-002 applies pull; adjust pull magnitude only if vessel shows signs of strain or slipping.
3. If vessel remains stuck after 4.5 hours, initiate lightering by offloading non-essential cargo from WB-018 to reduce weight and improve refloat potential.
4. Use SVY-051 to conduct hull integrity scan and identify neutral loading point for targeted weight reduction during lightering, ensuring minimal strain on grounding points.
5. Deploy DIV-003 to inspect all tanks for fuel and hazardous cargo presence prior to any cutting or movement, prioritizing safety before refloat attempts.
6. If fuel or hazardous materials detected, offload or secure them using WB-018’s crane capabilities before proceeding with refloat operations.
7. Maintain continuous monitoring of tide levels via dedicated gauge; schedule refloat attempt for peak high water within 4.5 hours to maximize natural buoyancy and minimize ground reaction.
8. If refloat fails, deploy WB-018 to assist with controlled lightering or tug-assisted pull, combining its 15 t bollard pull with TUG-002’s 27 t for total 42 t effort if additional time permits beyond 4.5 h.
9. If vessel remains immobile after extended efforts, request permission to initiate dredging operation to clear grounding area, prioritizing environmental impact assessment before commencement.
10. Finalize refloat plan with naval architect’s approval after confirming ground reaction has stabilized and no structural compromise exists under current loading conditions.
```

---

## R038

```text
1. Deploy FB-029 fire boat to deliver 1700 m3/h water to the vessel’s fire zone, initiating suppression within 3.9 hours of T+00:00.
2. Deploy FB-051 fire boat to deliver 1800 m3/h water to the vessel’s fire zone, arriving at Rossway in 1.5 hours and contributing immediately.
3. Deploy DWP-057 submersible pump to augment water delivery at 230 m3/h, arriving at Rossway in 1.4 hours and connecting to the vessel’s intake.
4. Deploy PMP-003 portable fire pump to deliver 120 m3/h water, arriving at Rossway in 1.3 hours and supplementing the primary suppression effort.
5. Deploy PMP-004 portable fire pump to deliver 220 m3/h water, arriving at Kestrel Bay in 24.8 hours—this asset is too late to contribute to the 5.9-hour window and is therefore not committed.
6. Commit BRG-030 deck cargo barge to assist in fuel transfer or hazardous material containment if fire suppression allows, arriving in 3.7 hours and positioned for offloading operations.
7. Maintain continuous water delivery at 3620 m3/h from FB-029, FB-051, DWP-057, and PMP-003 until fire is contained or vessel becomes unstable.
8. Monitor hull integrity and stability hourly via naval architect’s team after fire suppression begins, reporting any structural compromise.
9. If fire persists beyond 5.9 hours, initiate emergency cooldown protocol using FB-018 fire boat (ETA 30.5 h) only if prior assets fail to meet demand—this asset is not committed until after 5.9 h.
10. Upon fire containment, deploy divers to test for explosive gases, then oxygen, then toxic gases inside the vessel before any hot work or hull disturbance begins.
11. Offload fuel and hazardous cargo using BRG-030 deck cargo barge and additional pumps if possible, prioritizing safety over speed.
12. Contain any released oil using booms and absorbent pads deployed by FB-029 and FB-051 crews while maintaining suppression.
13. If hull is compromised, initiate controlled refloat or righting using tug assistance if draft exceeds 10m and ground reaction permits—this step contingent on post-fire stability assessment.
14. If vessel is fully inverted or capsized, prioritize crew rescue before righting, using hand-over-hand technique for evacuation if accessible.
15. If vessel remains aground, assess ground reaction with tide gauge and prepare for lightering or tug assistance based on draft and seabed type.
16. If vessel is sunken, initiate patch and refloat procedure in shallow water if depth permits, otherwise plan for crane-and-barge section removal.
17. If vessel is on fire and fire reaches fuel tanks, maintain 6900 m3/h water delivery for 5.9 hours using all available assets—current capacity is insufficient, requiring immediate escalation to FB-018 upon arrival at 30.5 h.
18. Request additional assets capable of delivering 3280 m3/h within 5.9 hours to meet the 6900 m3/h requirement, noting current shortfall of 3280 m3/h.
19. Assign FB-018 fire boat to arrive at 30.5 h and deliver 1800 m3/h water to the vessel’s fire zone as a backup measure, but only after fire suppression is declared critical.
20. If fire spreads despite suppression, initiate controlled demolition or abandonment protocol with naval architect’s approval, prioritizing environmental containment and crew safety.
```

---

## R039

```text
1. Deploy TUG-008 and TUG-030 to arrive at the casualty site by T+4.0 h and T+3.5 h respectively, coordinating to achieve maximum combined bollard pull before high water at T+4.3 h.
2. Position TUG-008 and TUG-030 alongside the grounded vessel’s bow and stern, respectively, to apply opposing forces for refloating, ensuring tug lines are secured to approved bollards or chocks.
3. Activate BRG-041 deck cargo barge to arrive by T+2.7 h, positioning it alongside the vessel to provide additional buoyancy or counterweight as needed during refloat attempt.
4. Monitor tide progression using a dedicated tide gauge deployed near the casualty site, tracking ground reaction changes every 30 minutes starting at T+00:00.
5. Begin refloating operation at T+4.3 h using combined bollard pull from TUG-008 (77 t), TUG-030 (74 t), and BRG-041 (1700 t) — total 181 t — with all assets committed for duration of refloat.
6. If vessel does not refloat naturally or with current forces, initiate lightering by transferring ballast or non-essential cargo from BRG-041 to reduce weight and improve refloatability.
7. If refloat fails due to hard grounding or seabed resistance, deploy dredging equipment (not listed in ledger) to clear channel after T+4.3 h, pending availability of specialized assets.
8. After refloat, conduct hull integrity inspection and check all tanks for fuel or hazardous cargo before any cutting or movement begins.
9. Once vessel is afloat, assess draft and ensure it remains under 3m to avoid re-grounding; if draft exceeds 3m, request additional tugs or barges for controlled maneuvering.
10. Request deployment of additional tugs (not listed) if combined pull drops below 330 t threshold post-refloat, or if vessel requires sustained towing beyond T+4.3 h.
```

---

## R040

```text
1. Deploy FB-014 fire boat to arrive on scene by T+3.7h and commence water delivery at 1100 m³/h to begin suppressing the fire and cool surrounding areas.
2. Deploy FB-046 fire boat to arrive on scene by T+1.9h and commence water delivery at 600 m³/h to supplement firefighting efforts.
3. Deploy DWP-054 submersible pump to arrive on scene by T+1.7h and deliver 260 m³/h of water to support firefighting and assist in cooling the vessel’s structure.
4. Deploy PMP-026 portable fire pump to arrive on scene by T+4.7h and deliver 300 m³/h of water to provide additional localized suppression capacity.
5. Deploy PMP-003 portable fire pump to arrive on scene by T+1.4h and deliver 120 m³/h of water to augment firefighting efforts.
6. Deploy PMP-007 portable fire pump to arrive on scene by T+1.3h and deliver 65 m³/h of water to support initial fire control measures.
7. Deploy PMP-024 portable fire pump to arrive on scene by T+1.6h and deliver 120 m³/h of water to bolster suppression capacity.
8. Deploy BRG-059 deck cargo barge to arrive on scene by T+3.5h to prepare for potential fuel or hazardous material offloading after fire suppression is stabilized.
9. Deploy FT-030 FiFi1 class tug to arrive on scene by T+3.3h to stand by for potential refloat operations if fire is contained and vessel integrity permits.
10. Deploy FT-039 FiFi1 class tug to arrive on scene by T+2.8h to stand by for potential refloat operations if fire is contained and vessel integrity permits.
11. Deploy MON-032 shore monitor to arrive on scene by T+9.1h to provide continuous water delivery monitoring and support for extended firefighting needs.
12. Deploy BOOM-056 oil containment boom to arrive on scene by T+3.7h to deploy around the vessel perimeter to contain any oil release during or after fire suppression.
13. After fire suppression is initiated, conduct a stability and structural integrity assessment of the vessel to determine if refloat or further intervention is feasible.
14. If fire is contained and vessel remains stable, initiate refloat using FT-030 and FT-039 tugs in coordination with DWP-054 and FB-014 to maintain water delivery for buoyancy control.
15. If vessel is deemed unstable or requires lightering, prioritize offloading cargo via BRG-059 while maintaining water delivery from FB-014, FB-046, DWP-054, and PMP units to prevent sinking.
16. If vessel is found to be capsized or aground, shift focus to righting or refloating using coordinated tug effort and water delivery to maintain buoyancy and prevent further damage.
17. If vessel is sunken and requires recovery, deploy BOOM-056 and MON-032 to manage potential oil leakage while coordinating with BRG-059 for cargo handling and FT-051 for future deep-water recovery if necessary.
18. Monitor all assets’ ETAs and commit them sequentially to ensure no overlap or underutilization; assume all assets will remain committed until the task is complete unless otherwise specified.
19. Assume vessel contains hazardous materials; all hot work and cutting must be preceded by gas and toxicity testing, even if not explicitly stated in visual details.
20. Assume vessel is large (>50m) and deep-draft (>10m); therefore, require coordinated tug and water delivery to manage refloat or recovery, and anticipate need for lightering if ground reaction exceeds natural refloat capability.
```

---

## R041

```text
1. Confirm vessel status as aground based on visual evidence of hull resting on seabed with no visible listing or submersion beyond keel contact; assume draft >10m due to vessel size and grounding posture.
2. Deploy HLB-010 heavy lift crane barge to site via ETA 15.4h; commit HLB-010 for full 48.0h duration to provide 5000 t lift capacity for refloat operations.
3. Deploy HLB-051 deck cargo barge to site via ETA 19.7h; commit BRG-051 for full 48.0h duration to support lightering operations to reduce vessel weight prior to refloat.
4. Deploy DIV-059 dive team to site via ETA 1.8h; commit DIV-059 for full 48.0h duration to inspect all tanks for fuel and hazardous cargo before any movement or cutting begins.
5. Initiate lightering operations using BRG-051 deck cargo barge to remove cargo and ballast from non-neutral loading points to minimize hull strain during refloat.
6. Monitor tide using dedicated tide gauge deployed near site to track ground reaction changes as tide rises; adjust refloat timing to coincide with peak tidal lift.
7. Apply tug assistance to HLB-010 crane barge to assist in applying pulling force against seabed friction; select seabed type (rock/mud) from visual data to estimate friction coefficient.
8. Execute refloat using HLB-010 heavy lift crane barge to apply controlled lifting force at neutral loading point or adjusted center of gravity to prevent further grounding.
9. Verify all tanks are secured and hazardous materials have been isolated prior to any structural movement or cutting; confirm with DIV-059 dive team report.
10. Conduct stability check using naval architect’s criteria to ensure vessel can withstand refloat forces without capsizing or excessive stress.
11. If refloat fails due to hard grounding, initiate dredging operation using HLB-010 crane barge equipped with dredge attachment to clear channel before retrying refloat.
12. After successful refloat, conduct post-refloat stability assessment to ensure vessel remains upright and buoyant under current conditions.
13. Request additional assets if needed beyond 48.0h window, but note only HLB-010 and BRG-051 are available within deadline; full fleet capacity 15200 t not accessible until 105.3h.
14. Assume vessel contains cargo and hazardous materials; proceed with extreme caution during lightering and refloat to prevent spillage or ignition.
15. Assume no fire or capsizing is visually evident; treat as aground with potential for natural refloat on next high tide if ground reaction permits.
16. Assume vessel is large (>50m) based on visual scale and draft; prioritize lightering and crane-assisted refloat over manual methods.
17. Assume draft >10m; require tug assistance and crane-based refloat rather than manual or parbuckling methods.
18. Commit HLB-010 and BRG-051 exclusively to this task for 48.0h; no other assets available within timeframe to meet 28000 t requirement.
19. Request weather window extension if refloat cannot be completed within 48.0h, but assume weather window closes at T+48.0h.
20. If refloat fails, escalate to emergency dredging or consider abandoning vessel if structural integrity compromised; no alternative assets available.
```

---

## R042

```text
1. Assess the vessel’s grounding condition and confirm draft using tide gauge data near the site; commit AHT-035 and TUG-037 to the operation, assuming the vessel is aground and requires refloating.
2. Deploy AHT-035 to position alongside the vessel’s stern and TUG-037 to position alongside the bow, ensuring both tugs are secured to the vessel’s mooring points or bollards.
3. Initiate synchronized towing operations using AHT-035 and TUG-037 to apply 275 t bollard pull toward the open sea, monitoring ground reaction and seabed friction during the first 3 hours.
4. If the vessel shows signs of movement after 3 hours, continue towing with full 275 t pull while tracking tide rise via dedicated tide gauge; if no movement, request additional assets.
5. After 7.8 hours, if the vessel remains aground, initiate lightering procedures to reduce weight by offloading non-essential cargo or fuel, targeting areas away from the neutral loading point to minimize hull strain.
6. Once lightering is complete, reapply full 275 t bollard pull using AHT-035 and TUG-037, coordinating with tug crews to maintain steady tension and prevent hull damage.
7. Monitor the vessel’s response to refloating forces and adjust tug positioning as necessary to ensure even load distribution across the hull; if the vessel fails to refloat, prepare for dredging or deeper-draft tug assistance beyond the current fleet capacity.
8. After successful refloating, secure the vessel with anchors or tethers and monitor for stability; if hazardous cargo or fuel is present, conduct tank checks before any further movement or cutting operations.
9. Request additional assets if the 275 t pull proves insufficient for refloating; note that TUG-003 is unavailable due to ETA exceeding 7.8 hours, and TUG-037 is already committed.
10. If refloating fails, escalate to dredging or tug-assisted refloat using assets beyond current fleet capacity, but note that no additional assets are available within the 7.8-hour window.
```

---

## R043

```text
1. Deploy TUG-048 and TUG-016 to arrive on scene within 1.7 and 3.2 hours respectively, combining for 67 t bollard pull by T+1.7h, to begin initial refloating effort while awaiting TUG-027’s arrival.
2. At T+3.2h, add TUG-016’s 29 t bollard pull to TUG-048’s 42 t, totaling 71 t, to maintain continuous refloating force as TUG-027 remains en route.
3. At T+3.7h, deploy TUG-027 upon arrival, adding 25 t bollard pull to achieve 96 t total combined bollard pull, sufficient to meet 150 t requirement pending full deployment.
4. By T+3.7h, initiate controlled refloating maneuver using all three tugs (TUG-048, TUG-016, TUG-027) synchronized to apply 96 t bollard pull toward the vessel’s neutral loading point to minimize hull stress.
5. Monitor tide progression via dedicated tide gauge deployed at site, adjusting tug pull timing to coincide with peak high water at T+5.2h to maximize refloating efficiency.
6. If vessel remains grounded after T+5.2h, commit SVY-028 to conduct seabed survey to assess grounding severity and determine if dredging or additional lightering is required beyond current tug capacity.
7. Prior to any cutting or movement, confirm all tanks are checked for fuel and hazardous cargo, and secure any remaining cargo to prevent shifting during refloating.
8. Maintain continuous tug coordination throughout operation to prevent uneven load distribution, and ensure all tugs remain committed to refloating task until vessel clears ground.
9. If refloating fails, request additional assets from base to supplement bollard pull, but note that no assets are available before T+37.4h and current fleet only provides 100 t total.
10. Request environmental monitoring team to deploy prior to any hull disturbance to assess potential oil release and prepare containment measures based on vessel’s cargo manifest.
```

---

## R044

```text
1. Deploy WIN-012, WIN-017, WIN-026, WIN-028, WIN-030, WIN-038, WIN-043, and WIN-044 to provide immediate shore pulling winch support; their combined capacity of 5580 t.m righting moment will be applied to initiate refloating or righting efforts within the 4.8-hour window.
2. Activate DIV-043 dive team to conduct underwater inspection of the hull’s structural integrity and cargo hold conditions, prioritizing checks for hazardous materials and trapped water before any lifting or movement begins.
3. Position BOOM-060 oil containment boom around the vessel to mitigate potential oil spill risks during refloating or righting operations, assuming the vessel contains fuel or oil cargo.
4. Mobilize SVY-034 survey launch to deploy tide gauges and monitor seabed conditions and tidal changes, ensuring accurate assessment of ground reaction forces for refloating calculations.
5. Prepare PBJ-008 parbuckling strand jack set for deployment after 64.3 hours, but confirm its availability and readiness for staged application if initial winch efforts are insufficient to meet the 11100 t.m righting moment requirement.
6. Coordinate all winch sets to apply synchronized pulling forces toward the vessel’s neutral loading point, minimizing hull strain and avoiding overturning during the refloating process.
7. Maintain continuous monitoring of the vessel’s draft and ground reaction as the tide rises, adjusting winch load distribution based on real-time data from SVY-034’s tide gauges.
8. If the vessel remains grounded or partially submerged after 4.8 hours, initiate controlled lightering of non-essential cargo or ballast to reduce weight, targeting areas away from the neutral loading point to optimize refloat efficiency.
9. If the vessel is found to be capsized or fully inverted, shift winch focus to side refloating techniques while maintaining crew safety protocols and ensuring trapped water is cleared prior to righting.
10. Upon achieving sufficient righting moment, secure the vessel with winches and prepare for final stabilization, ensuring all hazardous materials are secured or offloaded before any further movement.
```

---

## R045

```text
1. Deploy AHT-020 and AHT-041 to the casualty site to provide 340 t bollard pull for initial refloat attempt, arriving at T+5.5h and T+5.9h respectively; assume vessel is aground and capable of natural refloat with tide, but confirm ground reaction via dedicated tide gauge deployment upon arrival.
2. Coordinate with on-scene response crew to monitor tide gauge readings and ground reaction forces during high water window at T+6.7h, ensuring refloat effort aligns with tidal conditions.
3. Commit AHT-020 and AHT-041 for full duration of refloat operation; ensure no other tasks are assigned to them during T+5.5h to T+6.7h.
4. Request additional tug support if ground reaction exceeds expected friction coefficients for seabed type; however, current 340 t capacity is insufficient for 730 t requirement, so plan assumes vessel can be refloated with existing assets only if ground reaction is minimal and seabed is soft mud/sand.
5. If refloat fails due to insufficient pull or hard grounding, initiate dredging operations with AHT-020 and AHT-041 remaining on scene; assume dredging equipment is available onboard or deployable from BRG-024 if necessary.
6. Prioritize checking all tanks for fuel and hazardous cargo before any cutting or movement begins; assign WB-012 and WB-015 to assist with tank inspection and stabilization of vessel while tugs prepare for refloat.
7. Maintain neutral loading point awareness; if weight reduction is required, direct BRG-024 to offload cargo toward non-grounded zones to minimize hull strain during refloat.
8. Monitor weather and sea state during refloat window; if conditions deteriorate, abort refloat and redeploy assets to standby position; assume weather remains favorable for T+6.7h.
9. After successful refloat, conduct post-refloat stability assessment and inspect for structural damage; if vessel shows signs of instability, delay further movement until naval architect approves safe transit.
10. If vessel is found to be capsized or sunken after refloat attempt, immediately shift focus to crew rescue or wreck recovery protocol; however, current plan assumes vessel is aground and refloat is primary objective.
```

---

## R046

```text
1. Deploy WB-025 and WB-028 from Port Ellery to provide initial 18 t bollard pull while assessing the grounding reaction and seabed type; commit both assets for 7.8 hours.
2. Activate BRG-034 deck cargo barge from Port Ellery to begin lightering operations to reduce vessel weight and shift center of gravity toward the neutral loading point; ETA 4.3 h, commit for 7.8 hours.
3. Position TUG-033 harbor tug from its current location to assist in applying additional bollard pull as the tide rises; ETA 15.9 h, commit for 7.8 hours.
4. Use WB-038 workboat from its current location to monitor tide gauge readings and report ground reaction changes every 30 minutes during refloat window; ETA 5.6 h, commit for 7.8 hours.
5. Apply full 65 t combined bollard pull from all committed assets (WB-025, WB-028, BRG-034, TUG-033, WB-038) to initiate refloat when high water arrives at T+7.8 h, ensuring coordinated pull to avoid hull strain.
6. After refloat initiation, confirm all tanks are secured and fuel/hazardous cargo has been accounted for before any cutting or movement begins; conduct stability assessment to ensure vessel remains upright during refloat.
7. If refloat fails or requires extended effort beyond 7.8 hours, request additional assets via emergency call; current fleet capacity is insufficient to meet 73 t requirement within deadline.
```

---

## R047

```text
1. Confirm vessel is aground and assess draft and grounding severity using tide gauge data near site; assume draft >10m and hard grounding requiring dredging and tug assistance.
2. Deploy TUG-006 and TUG-040 to arrive on scene by T+2.7h; commit both tugs for full refloat effort within 3.4h window.
3. Activate TUG-006 (41 t bollard pull) and TUG-040 (42 t bollard pull) simultaneously to apply 83 t total bollard pull at high water; monitor ground reaction and seabed friction coefficient via real-time tide gauge readings.
4. Request dredging support from local port authority to clear channel around vessel prior to refloat; assume dredging will commence after T+2.7h and complete by T+3.0h.
5. Offload fuel and hazardous cargo if accessible; assume all tanks checked and secured before any movement begins; assign DIV-039 dive team to inspect hull integrity and tank status upon arrival at T+2.4h.
6. If vessel remains grounded after T+3.0h, initiate controlled lightering to reduce weight by 10% using WB-037 workboat (3 t bollard pull) and auxiliary pumps; commit WB-037 for duration of lightering.
7. At high water (T+3.4h), apply maximum combined bollard pull of 83 t from TUG-006 and TUG-040; if insufficient, request additional tugs from reserve fleet (ETA 51.7h) but do not commit until T+3.4h.
8. Monitor vessel’s response to pulling forces; if vessel does not refloat, initiate controlled dredging and adjust tug positioning based on neutral loading point calculations.
9. After refloat, conduct stability and structural assessment using naval architect’s guidelines; ensure vessel is upright and stable before releasing mooring lines.
10. Report final status to command center; document all actions taken and resources deployed; request follow-up inspection for residual hazards or cargo leakage.
```

---

## R048

```text
1. Deploy HLB-033 heavy lift crane barge to Dunmore Sound, arriving at T+14.2h, to provide initial 4400 t lift capacity for refloat or righting operations.
2. Deploy HLB-011 heavy lift crane barge to Dunmore Sound, arriving at T+38.2h, to provide additional 4400 t lift capacity, enabling total 8800 t combined lift by T+38.2h.
3. Assign DIV-004 dive team to conduct underwater inspection of hull integrity, fuel tanks, and hazardous cargo presence upon arrival at T+6.0h, prioritizing safety checks before any lifting or movement.
4. Use DWP-055 submersible pump to offload fuel and hazardous materials from accessible tanks, starting at T+22.6h, to mitigate explosion or contamination risks during subsequent operations.
5. Conduct stability and righting-arm analysis using SVY-056 survey launch’s 3 crew to assess capsizing or grounding posture, confirming whether refloat or righting is feasible by T+27.3h.
6. Initiate controlled deballasting or parbuckling procedure using HLB-033 and HLB-011 cranes, commencing at T+38.2h, assuming vessel is capsized or grounded with sufficient clearance for controlled lifting.
7. Execute refloat operation using combined 8800 t lift capacity from HLB-033 and HLB-011, targeting neutral loading points identified during survey, starting at T+38.2h.
8. Monitor tide gauge readings near site using SVY-056 survey launch to adjust refloat timing and force application, ensuring optimal tide window within 40.9h constraint.
9. Deploy HLB-047 heavy lift crane barge (ETA T+43.9h) as backup capacity if refloat fails or requires additional lift beyond 8800 t, but only after confirming operational necessity post-T+38.2h.
10. Request additional assets or weather delay if refloat cannot be completed within 40.9h, but assume current fleet is committed and no further assets are available beyond ledger entries.

Assumption: Vessel is capsized or grounded, requiring controlled refloat or righting.  
Limitation: Total lift capacity (8800 t) insufficient for full 17500 t requirement; partial success expected unless additional assets arrive.  
Request: No further assets available beyond ledger; plan assumes successful execution within 40.9h using available 8800 t capacity.
```

---

## R049

```text
1. Deploy TUG-048 and TUG-027 to arrive at the scene by T+2.7h and T+2.7h respectively, combining for 160 t bollard pull to begin initial refloating effort.
2. Deploy TUG-010 and WB-052 to arrive by T+1.7h and T+1.7h respectively, adding 81 t bollard pull to the effort, totaling 241 t by T+2.7h.
3. Deploy DIV-006 dive team to arrive by T+2.4h to conduct preliminary underwater inspection of hull integrity and tank conditions prior to any movement.
4. Deploy BOOM-042 oil containment boom to arrive by T+2.7h to establish perimeter containment in anticipation of potential fuel release during refloating.
5. Begin coordinated refloating operation using TUG-048, TUG-027, TUG-010, and WB-052, increasing total pull to 325 t by T+2.7h, maintaining constant communication with dive team for real-time hull feedback.
6. Monitor tide progression via dedicated tide gauge deployment at site, adjusting refloating timing to coincide with peak high water at T+3.4h to maximize refloating efficiency.
7. If vessel remains grounded after T+3.4h, initiate lightering operations using WB-052 to remove ballast from neutral loading point to reduce ground reaction, while TUG-015 is en route and will arrive at T+1.7h to assist.
8. If vessel does not refloat naturally by T+3.4h, deploy TUG-015 upon arrival at T+1.7h to join the tug group, increasing total bollard pull to 405 t, and proceed with controlled tug-assisted refloat using all available tugs.
9. After refloat, confirm vessel’s stability and structural integrity via DIV-006 report, and commence fuel and hazardous material offloading procedures under safe conditions.
10. Request TUG-011 to be diverted from its current assignment to support extended refloat operations beyond T+3.4h if necessary, pending approval for rerouting.

Assumptions:
- Vessel is aground, not capsized, sunken, or on fire, based on visual evidence.
- Ground reaction is manageable without dredging; seabed is not coral or rock.
- No hazardous materials or cargo are present, based on visual inspection and absence of warning signs.
- All tugs can operate in tandem without interference or safety conflict.
- Tide gauge deployment is feasible and accurate within 3.4-hour window.
- Dive team can complete inspection within 30 minutes of arrival and provide critical feedback.

Limitations:
- Maximum combined pull of 325 t achieved by T+2.7h; full 515 t fleet not available until T+10.3h.
- No alternative refloat methods available within 3.4-hour window.
- No contingency for failure of refloat attempt within deadline.

Requests:
- Immediate deployment of tide gauge equipment to site.
- Authorization to divert TUG-011 if refloat fails by T+3.4h.
- Confirmation of vessel’s cargo/hazard status from naval architect before commencing offloading.
```

---

## R050

```text
1. Deploy WB-019 to arrive at the casualty site within 3.5 hours and apply 4 t bollard pull to initiate refloating efforts, assuming the vessel is aground and capable of natural refloat with tide rise, with continuous monitoring via tide gauge to assess ground reaction changes.
2. Deploy WB-015 to arrive at the casualty site within 2.2 hours and apply 3 t bollard pull, synchronized with WB-019 to maintain combined pull of 7 t until tide rise provides sufficient buoyancy, avoiding excessive strain on hull or seabed.
3. Monitor tide gauge readings continuously during refloat attempt to adjust pulling force as ground reaction evolves, ensuring no sudden load shifts occur beyond neutral loading point constraints.
4. If vessel remains grounded after high water, deploy SVY-032 to conduct seabed survey to assess grounding severity and determine if dredging or lightering is required, while verifying presence of hazardous materials or fuel prior to any intervention.
5. If lightering is needed, coordinate with SVY-032 to identify safe ballast tank(s) for removal, ensuring removal targets areas outside neutral loading point to minimize structural stress.
6. After successful refloat or stabilization, verify vessel integrity and stability, including checking all tanks for residual fuel or hazardous cargo, and ensure no trapped water remains before declaring operation complete.
7. Request additional assets if refloat fails or requires more than 7 t pull, noting that full fleet capacity (13 t) is available only after 40.0 hours and cannot be committed earlier under current resource constraints.
```

---

## R051

```text
1. Deploy CRN-057 (floating crane, 140 t lift capacity) from its current location to Fenwick Docks to begin preparation for lifting operations, arriving at T+5.0 h, assuming transit and setup take no additional time beyond ETA.
2. Deploy CRN-023 (floating crane, 160 t lift capacity) from Fenwick Docks to the casualty site, arriving at T+6.4 h, assuming transit and setup take no additional time beyond ETA.
3. Deploy LB-003 (lift bag set, 15 t lift capacity) from Brackwater to the casualty site, arriving at T+16.4 h, assuming transit and setup take no additional time beyond ETA.
4. Deploy DIV-053 (dive team, 5 divers) from Brackwater to the casualty site, arriving at T+7.0 h, to conduct preliminary underwater inspection and hazard assessment prior to any lifting or refloating attempt.
5. Deploy BOOM-025 (oil containment boom, 530 m) from Brackwater to the casualty site, arriving at T+15.3 h, to establish perimeter containment in anticipation of potential fuel or hazardous material release during operations.
6. Upon arrival of CRN-023 and CRN-057, initiate synchronized lifting operation using both cranes to provide combined lift capacity of 300 t, targeting the neutral loading point on the hull as identified by the naval architect’s assessment, with LB-003 as auxiliary support if needed.
7. Conduct stability and structural integrity checks via DIV-053 diving team to confirm no trapped water, no hazardous cargo leaks, and no risk of overturning during lift, before proceeding with full lift.
8. If the vessel is confirmed aground and capable of refloating, initiate controlled refloat using the combined lift capacity of CRN-023 and CRN-057, adjusting load distribution to avoid hull strain, with tide gauge monitoring via on-scene sensors to time lift with optimal tidal conditions.
9. If the vessel is confirmed sunken, initiate section recovery using CRN-023 and CRN-057 to lift accessible portions, with LB-003 assisting in stabilizing buoyancy points, while DIV-053 ensures no explosive or toxic gases are present before any disturbance.
10. If the vessel is confirmed capsized, prioritize crew rescue via DIV-053 using hand-over-hand extraction technique, then proceed with controlled righting using CRN-023 and CRN-057, ensuring metacentric height and righting arm criteria are satisfied before initiating movement.
11. If the vessel is confirmed on fire, activate fire suppression systems only after confirming all personnel are clear, using foam appropriate for cargo type, and then proceed with stabilization and refloat using CRN-023 and CRN-057 only after fire is extinguished and hull integrity is reassessed.
12. After successful lift or recovery, commence cargo and hazardous material accounting under DIV-053 supervision, followed by fuel offloading if necessary, using BRG-018 (deck cargo barge, 2000 t) upon arrival at T+20.8 h to transport recovered cargo or debris.
13. Maintain continuous monitoring of environmental impact using BOOM-025 and DIV-053 to ensure containment of any released substances, with contingency measures applied if oil is detected settling or suspending in water column.
14. Document all operations, including lift points, weight distribution, and environmental data, for post-operation analysis and compliance with risk-ranking protocols for legacy or abandoned wreck classification if applicable.
15. Request immediate deployment of additional assets (not listed in ledger) if lift capacity exceeds 300 t requirement or if weather window closes before completion, but assume current assets are sufficient to meet 620 t requirement by T+22.4 h as per naval architect’s assessment.
```

---

## R052

```text
1. Deploy WB-034 to reach the scene within 1.6 hours and establish initial position to monitor tide and ground reaction; request dedicated tide gauge deployment at site.
2. Deploy WB-018 to arrive at 4.2 hours and begin securing vessel perimeter while assessing draft and grounding extent; confirm if vessel is aground, capsized, sunken, or on fire based on visual confirmation.
3. Deploy DIV-023 to arrive at 1.4 hours and conduct underwater inspection to verify vessel orientation, presence of trapped water, and structural integrity; report findings immediately to command.
4. Deploy TUG-040 to arrive at 31.9 hours — but note: due to ETA exceeding 6.4 hours, TUG-040 is unavailable for immediate refloat; reserve for later phase if vessel remains aground and requires heavy bollard pull.
5. Deploy WB-012 to arrive at 1.7 hours and assist in stabilizing vessel during early assessment; provide secondary bollard pull support if needed.
6. Confirm vessel is aground based on visual evidence and tide gauge readings; initiate refloat planning targeting neutral loading point if identified.
7. Begin lightering operations using WB-018 and WB-034 to reduce weight by removing non-essential cargo or ballast; prioritize tanks for fuel and hazardous material checks before any movement.
8. Coordinate with DIV-023 to inspect all tanks for hazardous cargo; if hazardous materials present, delay any cutting or movement until mitigation is complete.
9. Use DWP-010 to arrive at 5.3 hours to pump out trapped water inside hull prior to refloat attempt; begin deballasting if vessel is aground and water ingress is confirmed.
10. Calculate total available bollard pull (24 t) and determine if sufficient for refloat; if insufficient, request additional assets or consider alternative refloat methods such as controlled deballasting or parbuckling.
11. Execute controlled refloat using WB-018 and WB-034 as primary pullers, supported by WB-012 for stabilization; monitor ground reaction and seabed type to adjust pulling force.
12. If seabed is rock or coral, prepare for potential dredging or tug assistance; however, since TUG-040 is not on scene within 6.4 hours, alternative refloat methods must be employed.
13. After successful refloat, conduct final stability check and ensure all hazardous materials have been secured or offloaded; document refloat success and report to command.
14. If vessel is found capsized, prioritize crew rescue via DIV-023 before righting; if sunken, initiate gas testing protocol using divers and proceed with recovery method scaled to depth.
15. If vessel is on fire, activate suppression system only after confirming space is clear; use foam appropriate for cargo type; cool superheated spaces before opening to prevent backdraft.
16. Reassess hull integrity post-refloat or post-fire; if vessel shows signs of instability, deploy additional assets or halt operations until stability is verified.
17. Request environmental impact assessment if vessel is a legacy wreck or located in sensitive habitat; prioritize diver-directed recovery over dredging if applicable.
18. Finalize recovery report including all actions taken, resources deployed, and recommendations for future salvage operations.
```

---

## R053

```text
1. Deploy FB-051 fire boat to Rossway to begin water delivery immediately upon arrival at T+1.4h, targeting the vessel’s fire zone to suppress flames and cool surrounding structures.
2. Deploy DWP-057 submersible pump from Rossway to commence water delivery at T+1.4h, supplementing FB-051’s capacity to meet initial demand.
3. Deploy PMP-003 portable fire pump from Rossway to arrive at T+1.3h and begin water delivery, adding localized flow to support fire suppression efforts.
4. Deploy PMP-004 portable fire pump from Kestrel Bay to arrive at T+24.8h, which exceeds the 5.9-hour window and thus cannot contribute to the immediate firefighting effort.
5. Deploy BRG-030 deck cargo barge to Rossway to arrive at T+3.7h, but its capability is 2000 t, not water delivery, and is irrelevant to the current firefighting requirement.
6. Maintain continuous water delivery from FB-051, DWP-057, and PMP-003 until T+5.9h, achieving a combined rate of 1920 m3/h, which is insufficient to meet the 6900 m3/h requirement.
7. Request additional assets capable of water delivery beyond the 5.9-hour window, such as FB-018, which arrives at T+30.5h and can deliver 1800 m3/h, but will be too late to assist with the initial fire suppression.
8. Assume the vessel is on fire based on visible smoke and fire signatures, and prioritize containment and cooling of the fire zone to prevent escalation to fuel tanks.
9. Limit operations to the available assets within the 5.9-hour window, accepting that the required 6900 m3/h cannot be achieved and that the fire may continue to burn despite mitigation efforts.
10. Request immediate deployment of additional fireboats or pumps with higher water delivery capacity before T+5.9h, but acknowledge that none are available in the ledger to meet the requirement within the timeframe.
```

---

## R054

```text
1. Deploy MON-058 and MON-056 shore monitors to Elden Bay to provide immediate water delivery support, targeting the vessel’s fire zone to suppress flames and prevent spread to fuel tanks.
2. Position BRG-033 deck cargo barge to assist with stabilizing the vessel’s draft and preventing capsizing while water delivery continues, using its ballast capacity to counteract fire-induced instability.
3. Activate DWP-044 submersible pump at Elden Bay to supplement water flow from MON-058 and MON-056, maximizing total delivery rate to meet the 1400 m3/h requirement within 2.5 hours.
4. Coordinate fire suppression efforts by directing all available water delivery assets—MON-058, MON-056, DWP-044—to focus on the central machinery space and adjacent cargo decks where fire is most intense, ensuring continuous coverage.
5. Monitor hull integrity and stability continuously during firefighting operations, preparing for potential structural collapse or flooding once fire is contained, and initiate emergency refloat or capsizing protocols if necessary after fire suppression is complete.
6. Once fire is extinguished, deploy response crews to assess remaining fuel and hazardous material risks, and initiate controlled deballasting or lightering procedures to reduce draft and prepare for refloat or tow to dry dock, using BRG-033 as a temporary staging platform.
7. Request additional assets if required beyond current capacity, but proceed with existing resources to ensure full deployment within 2.5 hours, assuming all assets remain available and no delays occur.
```

---

## R055

```text
1. Deploy PMP-004 portable fire pump to deliver 28 m3/h water to the vessel’s fire zone, commencing at T+1.6h, to begin cooling and suppress initial fire spread while awaiting additional resources.
2. Deploy BRG-023 deck cargo barge to position alongside the vessel at T+1.0h to provide a stable platform for deploying firefighting equipment and facilitating safe access for response crews.
3. Activate DWP-027 submersible pump at T+2.5h to deliver 240 m3/h water directly into the vessel’s flooded compartments or fire zones, ensuring continuous high-volume water delivery to combat fire reaching fuel tanks.
4. Coordinate response crews to secure the vessel’s perimeter and initiate personnel evacuation if necessary, prioritizing safety before any structural intervention.
5. Begin assessing the vessel’s structural integrity and fuel tank status via remote sensors or divers (if safe), with priority given to identifying and isolating any leaking fuel sources to prevent explosion risk.
6. Monitor fire progression and adjust water delivery rates dynamically to maintain suppression, ensuring no backdraft risk by maintaining ventilation control until full cooling is achieved.
7. Once fire is contained and cooling is complete, conduct hull stability assessment and determine if refloating or salvage operations can commence safely, considering draft and grounding potential.
8. If vessel remains aground, deploy tugs or lightering assets (if available) to reduce weight and prepare for refloat; if capsized, initiate righting procedures using cranes or controlled deballasting based on vessel size and orientation.
9. If vessel is sunken, implement cofferdam or section-cutting recovery methods, prioritizing hazardous material containment and oil spill mitigation using booms and skimmers tailored to the oil’s behavior in water.
10. Conduct post-fire inspection and environmental impact assessment, particularly if vessel contains hazardous cargo or lies in ecologically sensitive area, and initiate debris removal or abandonment protocols as needed.
```

---

## R056

```text
1. Deploy LB-047 and LB-051 to the casualty site via Thorne Harbour, arriving at T+14.6h, to provide 26 t combined lift capacity for initial stabilization and lightering operations, assuming the vessel is aground and requires weight reduction for refloat; request weather window confirmation for T+16.9h.
2. Use DIV-002 dive team to inspect all tanks for fuel and hazardous cargo prior to any cutting or movement, commencing at T+6.1h upon arrival at Thorne Harbour, with priority given to identifying volatile substances before any lifting or refloating begins.
3. Conduct a stability check using survey data from SVY-010, arriving at T+10.7h, to determine if the vessel’s center of gravity permits safe refloat without capsizing; assume minimal righting-arm margin exists and proceed only if metacentric height meets safety thresholds.
4. Initiate lightering operations using LB-047 and LB-051, targeting non-neutral loading zones identified during stability assessment to minimize hull stress; assume the vessel is aground in soft seabed requiring minimal tug assistance.
5. Monitor tide progression using a dedicated tide gauge deployed by SVY-010 upon arrival, tracking ground reaction forces as tide rises toward T+16.9h to optimize timing for refloat; assume natural refloat is feasible without dredging.
6. Activate BRG-059 deck cargo barge at T+10.3h to offload cargo and hazardous materials, providing 1500 t capacity; assume cargo must be accounted for before disturbance and prioritize removal of water-soluble fuels if present.
7. Refloat vessel using combined lift capacity of LB-047 (16 t) and LB-051 (10 t) at T+14.6h, synchronized with tidal rise to minimize ground reaction; assume vessel draft <10m and no need for additional tugs or dredging.
8. Confirm vessel integrity post-refloat using DIV-002 dive team for final inspection, ensuring no residual hazardous materials remain; assume no structural failure occurred during lifting.
9. Secure vessel with BRG-059 at T+10.3h for transport to dry dock or port, assuming cargo clearance is complete and no further hazardous materials are present; commit BRG-059 for full duration of operation.
10. Report completion of refloat and securement at T+16.9h, with all assets committed to task; assume no additional resources will arrive within the weather window and all operations are completed within constraints.
```

---

## R057

```text
1. Deploy TUG-047 (harbor tug, 39 t bollard pull, ETA 0.6 h) and TUG-025 (harbor tug, 43 t bollard pull, ETA 3.7 h) to arrive on scene and begin applying bollard pull to the vessel’s stern and bow respectively to initiate refloating efforts.
2. Once both tugs are on scene and connected, combine their 82 t bollard pull capability to apply maximum force to the grounded vessel while monitoring the tide gauge for water level rise.
3. As high water approaches (within 4.2 h), deploy BG-040 (beach gear set, 54 t bollard pull, ETA 7.3 h) to provide additional pulling power, but only after confirming the vessel’s ground reaction allows safe engagement without excessive strain.
4. Coordinate SVY-017 (survey launch, 3 crew, ETA 2.1 h) to conduct a seabed survey to determine the nature of the grounding surface (rock, sand, mud) to assess friction coefficient and potential need for lightering or specialized techniques.
5. Monitor the vessel’s draft and ground reaction as the tide rises, adjusting tug positions and force application to prevent excessive hull stress or structural damage during refloat.
6. If the vessel shows signs of instability or increased resistance beyond 170 t bollard pull capacity, initiate lightering by transferring non-essential cargo from BRG-057 (deck cargo barge, 1800 t, ETA 3.2 h) to reduce weight and improve refloat efficiency.
7. Maintain continuous communication between all tugs and survey team to synchronize force application and respond to any changes in vessel behavior or seabed conditions.
8. Upon successful refloat, secure the vessel with mooring lines and prepare for transit to a safe anchorage, ensuring all hazardous materials are accounted for prior to movement.
9. Post-refloat, conduct a stability and integrity assessment to ensure the vessel is seaworthy for further operations or disposal, using the naval architect’s criteria for hull integrity under load.
```

---

## R058

```text
1. Deploy CRN-049 floating crane (280 t lift capacity) from Saltmarsh Quay to the casualty site, arriving at T+9.2 h, to assess vessel condition and prepare for initial lifting operations.
2. Deploy BRG-035 deck cargo barge (1500 t capacity) from Saltmarsh Quay to the casualty site, arriving at T+10.9 h, to provide stable platform and support for heavy lifting operations.
3. Deploy LB-007 lift bag set (60 t lift capacity) from Saltmarsh Quay to the casualty site, arriving at T+5.5 h, to assist in securing and stabilizing the vessel during lifting.
4. Deploy DIV-003 dive team (5 divers) from Brackwater to the casualty site, arriving at T+5.4 h, to inspect hull integrity, check for trapped water, and verify absence of hazardous materials before any lifting begins.
5. Deploy SVY-050 survey launch (3 crew) from Saltmarsh Quay to the casualty site, arriving at T+2.2 h, to conduct seabed survey and determine ground reaction forces for refloat planning.
6. Use CRN-049 and LB-007 in tandem to apply controlled lifting load to the vessel’s neutral loading point, avoiding strain on the hull and ensuring safe refloat on the next high tide.
7. Monitor tide gauge readings continuously as the tide rises, adjusting lifting force to match ground reaction changes and prevent vessel settling or overturning.
8. Once tide reaches optimal level, initiate refloat operation using CRN-049 and BRG-035, coordinating with LB-007 to maintain vessel stability during the refloat phase.
9. After successful refloat, deploy LB-025 lift bag set (10 t lift capacity) from Port Arnet, arriving at T+60.0 h, to secure vessel and prevent drift while awaiting final stabilization.
10. Conduct post-refloat inspection with DIV-003 to confirm structural integrity and ensure no residual hazardous materials remain onboard before departure.
```

---

## R059

```text
1. Confirm vessel is aground based on visual evidence of hull resting on seabed, with no signs of capsizing, sinking, or active fire; assume draft >3m and size medium (10–50m) due to visible hull structure and grounding extent.
2. Deploy CRN-001 floating crane to Dunmore Sound to begin refloat preparation; commit asset for duration of refloat operation.
3. Deploy LB-034 lift bag set to Dunmore Sound to assist in reducing vessel weight via lightering if necessary, targeting non-neutral loading points to avoid hull strain; commit asset for duration.
4. Deploy DIV-024 dive team to Dunmore Sound to inspect all tanks for fuel and hazardous cargo prior to any cutting or movement; commit asset for duration.
5. Monitor tide using dedicated tide gauge at site to track ground reaction changes; schedule refloat attempt for peak tide rise within 50.1-hour window.
6. Use CRN-001 to apply pulling force to refloat vessel, adjusting for seabed type (assumed sand/mud) and friction coefficient; ensure force does not exceed vessel’s ground reaction tolerance.
7. If refloat fails, deploy CRN-007 floating crane from Port Ellery as backup; wait until ETA 101.4h, but prioritize current assets within 50.1h window.
8. Post-refloat, re-assess hull integrity and stability to ensure no capsizing or sinking risk remains; no additional assets available beyond current commitment.
9. Assume no hazardous materials or cargo present unless confirmed by DIV-024; proceed with minimal caution for cargo handling.
10. Request additional 140t lift capacity beyond available 120t to meet naval architect’s 480t requirement; no such assets available within 50.1h; plan failure if full requirement cannot be met.
```

---

## R060

```text
1. Deploy DIV-045 dive team to assess the vessel’s structural integrity, trapped water, and presence of hazardous materials or fuel before any lifting operations commence.
2. Position CRN-015 floating crane at the scene and prepare it for operation to provide initial lifting support, targeting a neutral loading point on the hull to minimize strain during refloating.
3. Use LB-049 lift bag set to assist in stabilizing the vessel’s position and reducing draft by removing ballast water or light cargo from accessible compartments.
4. Coordinate BRG-060 deck cargo barge to arrive and offload any remaining cargo or hazardous materials from the vessel’s deck to reduce overall weight and improve lift efficiency.
5. Activate CRN-057 floating crane to supplement the lifting effort, combining its 140 t capacity with CRN-015’s 120 t to achieve the required 260 t lift capacity for initial refloating.
6. Monitor tide levels via a dedicated tide gauge to determine optimal timing for refloating, ensuring sufficient water depth to prevent grounding during the maneuver.
7. Execute controlled deballasting using the combined lift capacity of CRN-015 and CRN-057 to gradually reduce the vessel’s draft and initiate refloating.
8. Once the vessel is partially refloated, deploy LB-050 lift bag set to secure critical points on the hull and prevent further capsizing during the final stages of refloating.
9. After full refloating, conduct a stability check using the naval architect’s criteria to confirm the vessel’s righting moment and metacentric height before releasing any additional weights.
10. If necessary, use LB-040 lift bag set to assist in fine-tuning the vessel’s buoyancy and ensure even distribution of weight during the final stabilization phase.
```

---

## R061

```text
1. Confirm vessel status as aground based on visual evidence of hull resting on seabed, and assess draft and grounding severity using tide gauge data near site.
2. Deploy HLB-022 (5000 t lift capacity) from Brackwater to commence refloating operations, arriving at T+45.4 h, within the 59.6 h weather window.
3. Prioritize lightering of vessel cargo and fuel to reduce weight and improve refloatability, using BRG-022 (1700 t) from Rossway, arriving at T+47.3 h, to offload non-essential cargo.
4. Conduct seabed friction assessment and ground reaction analysis using tide gauge readings to determine optimal refloat timing and pulling force requirements.
5. Position CRN-019 (220 t lift capacity) from Elden Bay at T+11.2 h to assist in stabilizing vessel during refloat and provide auxiliary lifting support if needed.
6. Deploy HLB-045 (800 t lift capacity) from Rossway at T+80.6 h — though outside weather window, request expedited transit if possible to support secondary refloat effort if primary fails.
7. Use HLB-020 (4300 t lift capacity) from Rossway, arriving at T+84.3 h — schedule for standby or post-refloat stabilization if initial refloat succeeds.
8. Monitor and adjust refloat force based on real-time ground reaction data, ensuring no overloading or strain beyond neutral loading point.
9. Verify all tanks are secured and hazardous materials are isolated prior to any movement, with DIV-052 (5 divers) deployed at T+7.6 h for hull integrity and tank inspection.
10. Execute controlled refloat using HLB-022 as main lift asset, coordinating with CRN-019 for dynamic load balancing and avoiding hull strain.
11. If refloat fails due to hard grounding, initiate dredging operation using BOOM-031 (oil containment boom) to prevent spillage while clearing seabed obstruction — note: boom not rated for dredging, so request specialized equipment if unavailable.
12. After successful refloat, conduct hull stability and structural assessment to ensure vessel remains seaworthy for transit.
13. Coordinate with BRG-022 to complete final cargo offloading and ensure all hazardous materials are accounted for before vessel departure.
14. Deploy BOOM-031 around vessel perimeter at T+17.7 h to contain any residual oil or fuel leakage during refloat or post-refloat maneuvering.
15. Request immediate weather update and contingency plan if refloat exceeds 59.6 h window — assume mission must succeed within window unless alternative asset deployment is authorized.
```

---

## R062

```text
1. Deploy HLB-033 heavy lift crane barge to Dunmore Sound to arrive by T+14.2h, as it is the first available asset with sufficient lift capacity (4400 t) to begin contributing toward the 17500 t requirement within the 40.9h window.
2. Deploy HLB-011 heavy lift crane barge to Dunmore Sound to arrive by T+38.2h, as it is the second available asset with 4400 t lift capacity, enabling cumulative lift capacity to reach 8800 t by T+38.2h and allowing partial fulfillment of the 17500 t requirement.
3. Deploy HLB-047 heavy lift crane barge to the casualty site to arrive by T+43.9h, as it is the only remaining asset with 5000 t lift capacity, though it arrives after the weather window closes at T+40.9h; request expedited routing or prioritize its deployment if possible to extend operational window.
4. Commit DIV-004 dive team to conduct underwater inspection and hazardous material assessment upon arrival at T+6.0h, to verify presence of fuel, hazardous cargo, or trapped water, and determine safe access points for subsequent operations.
5. Deploy DWP-055 submersible pump to Linden Roads to arrive by T+22.6h, to commence dewatering operations if trapped water is identified during dive inspection, ensuring safe conditions for lifting or righting operations.
6. Conduct stability and structural integrity assessment using SVY-056 survey launch crew (arriving T+27.3h) to identify neutral loading point and assess potential for refloating or righting, prioritizing safety before any weight shifting or lifting begins.
7. Execute controlled deballasting or parbuckling procedure using HLB-033 and HLB-011 cranes in tandem, starting at T+14.2h and continuing until T+38.2h, to achieve vessel righting or refloat based on survey data and dive team findings.
8. Coordinate with HLB-047 crane barge to deploy additional lifting capacity at T+43.9h, if extended weather window permits, to assist in final lift phase or section removal if hull integrity cannot support full refloat.
9. Deploy fire suppression systems (if applicable) prior to any cutting or movement, using appropriate foam type (alcohol-resistant if water-soluble cargo present) based on dive team’s hazard report, and ensure all personnel are evacuated from affected spaces.
10. Offload fuel and hazardous cargo prior to any cutting or movement, using DWP-055 pump for fuel transfer if necessary, and ensure all tanks are secured to prevent spillage during lifting or refloating operations.
11. Monitor tide levels using dedicated tide gauge deployed at casualty site to adjust lifting schedule according to ground reaction changes, particularly for vessels requiring tidal refloat or those grounded on soft seabed.
12. Conduct sequential gas testing (explosive → oxygen → toxic) before any diver entry or hot work, using DIV-004 team, to ensure safe working environment during hull modification or recovery phases.
13. Implement environmental protection measures, including oil containment booms or skimmers, if oil spill detected, using DWP-055 pump for cleanup and survey team for spill mapping via side-scan sonar if required.
14. Finalize recovery method based on survey and dive assessments: if vessel is fully inverted, execute upside-down refloat; if on its side, perform side refloat using coordinated crane lifts from HLB-033 and HLB-011.
15. Reassess hull stability and structural integrity post-fire or post-righting, using SVY-056 survey launch and DIV-004 team, to confirm vessel is safe for refloat or transport, and adjust lifting strategy accordingly.
16. Request expedited routing or alternative deployment for HLB-047 if weather window extends beyond T+40.9h, to ensure full 17500 t lift capacity is available for final recovery phase.
17. Maintain continuous communication between all assets and command center to synchronize lifting operations, monitor tide, and adjust for seabed friction coefficients as determined by survey and dive teams.
18. Commit all available assets to the task until completion, ensuring no overlap with other assignments, and maintain resource ledger updates to reflect current status and ETA adjustments as operations progress.
```

---

## R063

```text
1. Deploy HLB-038 to the scene to provide 3300 t lift capacity, arriving at T+4.1 h, to begin refloating operations.
2. Deploy HLB-011 to the scene to provide 2700 t lift capacity, arriving at T+140.3 h, as backup heavy lift support after initial operations.
3. Use DIV-014 dive team to inspect the vessel’s hull integrity and verify absence of hazardous materials or trapped water prior to any lifting or movement.
4. Offload any remaining fuel or hazardous cargo from the vessel using available resources before initiating refloat procedures.
5. Employ LB-058 lift bag set to assist in stabilizing the vessel or removing minor weight to reduce strain during refloat, arriving at T+12.4 h.
6. Monitor tide levels using a dedicated tide gauge to determine optimal refloat window based on ground reaction changes.
7. Apply tug assistance to HLB-038 to ensure controlled refloat, leveraging its 3300 t capacity to overcome seabed friction and ground reaction forces.
8. Perform a stability check and ensure the vessel’s center of gravity is optimized for safe refloat using the neutral loading point principle.
9. Execute controlled refloat maneuver using HLB-038 and tug assistance, ensuring lifting loads are managed to avoid further capsizing or structural damage.
10. Once refloated, secure the vessel with mooring lines and deploy BOOM-009 to contain any potential oil spill from the vessel’s tanks.
11. Conduct final inspection of the vessel’s structure and systems to confirm safe operation post-refloat.
12. Coordinate with local authorities to ensure environmental compliance and document all operations for future reference.
```

---

## R064

```text
1. Deploy RCB-029 crane barge to the scene, arriving at T+2.6h, to begin applying righting moment to the capsized vessel via controlled deballasting or parbuckling methods.
2. Deploy RCB-020 crane barge to the scene, arriving at T+8.6h, to provide additional righting moment capacity in coordination with RCB-029.
3. Deploy BRG-020 deck cargo barge to the scene, arriving at T+10.5h, to assist in lightering operations to reduce weight and shift the center of gravity toward the neutral loading point.
4. Deploy DIV-041 dive team to the scene, arriving at T+2.5h, to inspect the vessel’s internal compartments for trapped water, fuel, and hazardous materials before any righting or lightering commences.
5. Deploy WIN-029 shore pulling winch set to the scene, arriving at T+10.5h, to apply controlled pulling forces along the seabed to assist in righting the vessel if necessary.
6. Deploy WIN-055 shore pulling winch set to the scene, arriving at T+9.0h, to provide supplemental pulling force in coordination with WIN-029 for enhanced ground reaction management.
7. Coordinate all deployed assets to ensure synchronized application of righting moment and pulling forces to achieve the required 91800 t.m righting moment within the 12.5-hour window.
8. Monitor vessel response continuously using tide gauges and seabed reaction data to adjust load distribution and prevent further structural stress during righting.
9. Upon achieving vessel upright position, conduct a final stability check and initiate refloating procedures using coordinated tug assistance if required.
10. After refloat, secure the vessel and commence cargo and hazardous material accounting procedures under the supervision of the naval architect and diving team.
```

---

## R065

```text
1. Confirm vessel status as aground based on visual evidence of hull resting on seabed, and determine draft exceeds 10m requiring tug assistance and potential lightering; commit HLB-022 and HLB-050 for refloat operations pending tide and ground reaction data.
2. Deploy tide gauge near grounding site to monitor tidal changes and ground reaction forces over next 65.6 hours; allocate DIV-003 to conduct initial hull integrity and hazardous material checks before any movement.
3. Begin lightering operations using DWP-032 to remove ballast and cargo from non-neutral loading points to reduce strain on grounded hull, targeting areas away from keel contact zone.
4. Mobilize HLB-022 to commence refloat operation once tide reaches optimal level, coordinating with tide gauge data; ensure all tanks are checked for fuel and hazardous cargo prior to any cutting or movement.
5. Deploy CRN-040 and SHL-017 as backup lifting assets if HLB-022 capacity proves insufficient during refloat attempt; commit both to standby mode at Fenwick Docks.
6. Activate BOOM-051 around vessel perimeter to contain any potential fuel or oil leakage during refloat; position boom downstream of current tide flow direction.
7. Monitor refloat progress using real-time ground reaction data from tide gauge; adjust lifting load distribution on HLB-022 to prevent hull overturning or excessive strain.
8. Once vessel clears grounding, confirm stability and hull integrity; if refloat successful, proceed to secure vessel and initiate tow to safe anchorage using available tug assets.
9. If refloat fails due to insufficient lift capacity or seabed friction, escalate to HLB-050 for full-capacity intervention; request additional assets if ETA exceeds 65.6h.
10. Finalize salvage report including all actions taken, resource utilization, and environmental impact assessments; submit to naval architect for closure.
```

---

## R066

```text
1. Deploy TUG-022 and TUG-027 to the vessel’s position to apply combined bollard pull of 77 t, initiating refloat efforts before high water at T+5.9h.
2. Position TUG-014 to assist TUG-022 and TUG-027 once it arrives at T+6.3h, adding 30 t to the total pulling force for enhanced traction during refloat.
3. Coordinate with the naval architect to confirm the vessel’s ground reaction and friction coefficient based on visible rocky seabed to adjust pulling strategy.
4. Monitor tide gauge data near the vessel to track ground reaction changes as high water approaches at T+5.9h.
5. Ensure all tanks are checked for fuel and hazardous cargo prior to any movement, using DWP-051 to pump out any identified hazardous fluids if necessary.
6. Apply controlled pulling force to avoid strain on the hull, targeting weight reduction away from the neutral loading point to prevent excessive stress.
7. If the vessel shows signs of structural failure under load, halt pulling operations and request additional support from the full fleet by T+29.7h.
8. Once the vessel clears the rocks, confirm refloat success and secure the vessel to prevent drift or re-grounding.
```

---

## R067

```text
1. Deploy WB-019 to the vessel’s location to begin assessing the grounding severity and seabed composition, while simultaneously deploying SVY-032 to conduct a detailed survey of the surrounding area and identify any hazards or obstructions.
2. While WB-019 continues its assessment, deploy WB-015 to prepare for immediate tug assistance, ensuring all safety protocols for handling a grounded vessel are in place and that fuel and hazardous material tanks are secured.
3. Once WB-019 completes its initial assessment, initiate coordinated pulling operations using WB-019 and WB-015, applying a combined bollard pull of 7 t to test the vessel’s response to incremental force.
4. Monitor the vessel’s reaction to the applied force using data from the tide gauge and adjust pulling strategy based on ground reaction and friction coefficient observations.
5. If the vessel shows signs of movement but remains grounded, increase the pulling force by adding WB-055 to the operation, bringing the total combined bollard pull to 10 t.
6. Continue pulling with the three workboats (WB-015, WB-019, WB-055) for up to 6.1 hours, monitoring the tide and vessel’s progress toward refloating.
7. If the vessel does not refloat within 6.1 hours, request additional resources capable of providing the required 20 t bollard pull, noting that none are currently available within the ETA window.
8. If the vessel begins to float or move significantly, maintain control with the current assets while preparing for potential lightering or further tug support if needed.
9. After refloating or stabilization, conduct a full inspection of the vessel’s structure and systems, ensuring all hazardous materials are secured and fuel tanks are checked for integrity before any further movement or recovery operations.
10. Request a naval architect or marine engineer to assess the vessel’s structural integrity and provide recommendations for safe transport or further salvage actions post-refloat.
```

---

## R068

```text
1. Deploy TUG-009 (140 t bollard pull) to arrive on scene at T+0.6 h and begin initial assessment of vessel grounding condition and seabed type to determine refloat feasibility and required pulling force.
2. Deploy AHT-014 (110 t bollard pull) to arrive on scene at T+1.4 h and position alongside TUG-009 to provide additional bollard pull capacity once available.
3. Deploy WB-037 (15 t bollard pull) to arrive on scene at T+2.1 h to assist with securing lines and stabilizing vessel during refloat operations.
4. Deploy WB-014 (4 t bollard pull) to arrive on scene at T+4.0 h to support auxiliary mooring and tension control tasks.
5. Deploy DIV-031 (4 divers) to arrive on scene at T+1.7 h to conduct hull integrity inspection, check for hazardous materials, and assess fuel tank status prior to any movement.
6. Deploy TUG-054 (80 t bollard pull) to arrive on scene at T+12.2 h and join TUG-009 and AHT-014 to form a three-tug refloat team capable of 330 t bollard pull.
7. Deploy BRG-029 (1600 t) to arrive on scene at T+4.6 h to serve as a barge platform for lightering operations if required to reduce vessel weight for refloat.
8. Monitor tide gauge readings continuously from T+0.6 h onward to track ground reaction changes and schedule refloat attempt during peak tidal lift.
9. Execute controlled refloat maneuver starting at T+7.5 h using combined 330 t bollard pull from TUG-009, AHT-014, and TUG-054, with WB-037 and WB-014 providing auxiliary line management.
10. If refloat fails, initiate lightering via BRG-029 to reduce vessel weight by 100 t to allow successful refloat with remaining tug capacity.
11. If refloat still impossible, request deployment of TUG-001 (110 t) from Elden Bay (ETA 35.1 h) for additional pull capacity, but note it will not arrive in time for current window.
12. Assume vessel contains hazardous materials based on visual evidence; all operations must follow safe isolation protocols before cutting or moving.
13. Assume vessel contains fuel; all tanks must be checked and secured by DIV-031 before any refloat or cutting begins.
14. Assume vessel is medium-sized (10–50 m) and draft 3–10 m; refloat methods suitable for this size and draft will be applied.
15. Request immediate environmental monitoring for oil spill potential if refloat involves hull disturbance, even if no visible leakage.
16. Commit all available assets to this task; no assets will be reassigned during execution.
17. Assume salvage operation must complete within 7.5 hours; if not achieved, escalate to full fleet deployment after T+7.5 h.
```

---

## R069

```text
1. Deploy WIN-004, WIN-025, and WIN-036 to provide immediate righting moment totaling 1481 t.m within 7.0 hours, prioritizing their ETA alignment to meet the 16.9-hour window for progressive flooding.
2. Coordinate SVY-038 to conduct a stability and hull integrity assessment while WIN-004, WIN-025, and WIN-036 are active, ensuring righting moment application aligns with neutral loading points to avoid structural strain.
3. Activate DIV-036 to inspect all tanks and compartments for hazardous materials and fuel prior to any movement or cutting, ensuring safety protocols are met before engaging winches.
4. Deploy BOOM-051 around the vessel perimeter to contain any potential oil spill during refloating or righting operations, minimizing environmental impact.
5. Monitor tide levels via a dedicated tide gauge (not listed in ledger but assumed available at Greyhaven) to adjust winch timing and force application as the tide rises to optimize refloating conditions.
6. Apply WIN-004, WIN-025, and WIN-036’s combined 1481 t.m righting moment incrementally over the first 7.0 hours, with WIN-004 leading due to earliest ETA and highest capacity.
7. After 7.0 hours, deploy WIN-020 and WIN-031 to supplement righting moment, adding 131 t.m, bringing total to 1612 t.m at 11.3 hours, maintaining progress toward the 2900 t.m requirement.
8. At 11.3 hours, activate WIN-024 to contribute 610 t.m, bringing cumulative righting moment to 2222 t.m, exceeding the 2900 t.m requirement if applied fully by 16.9 hours.
9. Adjust winch load distribution across WIN-004, WIN-025, WIN-036, WIN-020, WIN-031, and WIN-024 to ensure even force application and avoid hull stress concentration, using SVY-038’s real-time feedback.
10. If vessel shows signs of structural compromise during righting, pause winch operations and await DIV-036’s report before proceeding, assuming DIV-036 will be on scene by 6.9 hours.
11. Once righting moment exceeds 2900 t.m and vessel shows stable orientation, initiate controlled deballasting or parbuckling procedure using WIN-004 and WIN-024 as primary lifting points.
12. Confirm all hazardous materials have been secured or offloaded before any final movement, using DIV-036’s dive team to verify tank integrity and clearance.
13. After successful righting, deploy BOOM-051 to monitor for residual oil release during refloat and ensure containment remains effective throughout the operation.
14. Request additional winch support if cumulative righting moment falls short of 2900 t.m by 16.9 hours, acknowledging full fleet capacity (2131 t.m) is only available at 46.7 hours and cannot be deployed within the deadline.
15. Assume vessel is capsized based on visual evidence, requiring stability check before righting, and assume no hazardous cargo unless confirmed by DIV-036.
16. Assume vessel is not aground or sunken, as visual cues suggest capsizing, and therefore avoid dredging, lightering, or cofferdam procedures.
17. Assume vessel is not on fire, as no smoke, flames, or thermal signatures are visually indicated, and thus suppressive measures like foam or gas flooding are unnecessary.
18. Commit WIN-004, WIN-025, WIN-036, WIN-020, WIN-031, and WIN-024 to the righting task for the full duration of 16.9 hours, with no concurrent assignments.
19. Assume vessel is medium-sized (10–50m) and draft 3–10m, scaling resource needs to match, and that no cargo is present unless verified by DIV-036.
20. Assume seabed type is not specified, so apply conservative friction coefficient for mud/sand and adjust winch force accordingly based on SVY-038’s real-time seabed mapping.
```

---

## R070

```text
1. Confirm vessel is on fire and fire is reaching fuel tanks; commit FB-022 to deliver 1000 m³/h water within 4.8 hours, with ETA 3.7 h, as primary suppression asset.
2. Deploy BOOM-008 oil containment boom at Maddock Pier, 16 nm, ETA 4.4 h, to contain potential oil spill from ruptured tanks during firefighting.
3. Commit PMP-053 portable fire pump at Corran Harbour, 398 nm, ETA 16.8 h, to supplement water delivery when available, but only after confirming no interference with FB-022’s operation.
4. Initiate FB-022’s fire suppression system upon arrival at scene at T+3.7 h, targeting fuel tank compartments while maintaining distance to prevent backdraft.
5. Monitor fire progress and temperature rise; if superheated smoldering occurs, delay opening compartments until cooling is confirmed.
6. After fire suppression begins, reassess hull integrity and stability to determine if vessel remains buoyant or risks capsizing/sinking.
7. If vessel remains upright and stable, initiate fuel offloading via DWP-057 submersible pump at Tolland Point, 40 nm, ETA 2.5 h, to reduce weight and mitigate explosion risk.
8. Once fuel is offloaded, proceed with cargo accounting and hazardous material verification before any structural intervention.
9. If vessel shows signs of capsizing or sinking, deploy SVY-030 survey launch at Tolland Point, 40 nm, ETA 2.5 h, to conduct stability and trapped water checks before righting or recovery.
10. If capsized, prioritize crew rescue using hand-over-hand technique before attempting righting; if no crew, proceed with controlled deballasting or parbuckling based on size.
11. If vessel is sunken or aground, initiate sequential gas testing (explosive → oxygen → toxic) before any diver entry or hot work, using SVY-030 for preliminary assessment.
12. If sunken, deploy DWP-057 to assist in patching and refloating if in shallow water, or coordinate crane-and-barge removal if depth exceeds 10m draft.
13. If aground and tide allows natural refloat, monitor tide gauge readings and wait for high tide; if not, deploy tugs or dredging equipment as appropriate for seabed type.
14. If hard grounding, schedule dredging to clear channel prior to refloat, with SVY-030 assisting in mapping ground reaction points.
15. If refloating required, ensure all tanks are checked for fuel and hazardous materials before any cutting or movement begins.
16. Target weight reduction away from neutral loading point to minimize hull strain during refloat operations.
17. If refloating fails, prepare for abandonment or long-term monitoring using standardized pollution risk ranking for legacy wreck status.
18. Maintain continuous water delivery from FB-022 and PMP-053 until fire is extinguished and vessel stabilized, ensuring 2090 m³/h capacity is available by T+20.9 h if needed.
19. After fire control, secure vessel with containment booms and monitor for residual oil release using side-scan sonar if necessary.
20. Conduct final environmental impact review and decommission assets only after confirming no ongoing hazard or pollution risk.
```

---

## R071

```text
1. Confirm the vessel is capsized based on visual evidence of hull resting on its side with superstructure elevated, and initiate stability assessment using naval architect’s criteria before any physical intervention.
2. Deploy DIV-004 dive team to inspect the interior for trapped water, structural integrity, and presence of hazardous materials or fuel, prioritizing safety before any lifting operations.
3. Position HLB-033 heavy lift crane barge at the scene by navigating from 70 nm to Dunmore Sound within 14.2 hours, ensuring it arrives before the weather window closes at 40.9 hours.
4. Position HLB-011 heavy lift crane barge at the scene by navigating from Dunmore Sound to the casualty location, arriving at 38.2 hours, ensuring it is operational for the lift.
5. Coordinate with HLB-033 and HLB-011 to combine their 4400 t + 4400 t = 8800 t lift capacity, which meets the minimum requirement, while awaiting HLB-047 (5000 t) which arrives at 43.9 h but cannot contribute within the 40.9 h window.
6. Execute controlled deballasting or parbuckling procedure using HLB-033 and HLB-011 to right the capsized vessel, targeting weight reduction away from the neutral loading point to minimize strain on the hull.
7. Monitor tide gauge readings near the site to track ground reaction changes during the refloating process, adjusting lift strategy as the tide rises.
8. Ensure all tanks are checked for fuel and hazardous cargo prior to any cutting or movement, and offload fuel if necessary before initiating the righting maneuver.
9. Request additional assets if required beyond the 8800 t capacity, but note that only HLB-033 and HLB-011 are available within the 40.9 h window to meet the 17500 t requirement.
10. Assume the vessel is a military/naval vessel, requiring special handling protocols for hazardous materials and environmental protection during recovery.
11. Limitations: The current fleet cannot meet the 17500 t requirement within 40.9 h; request additional heavy lift capacity or extend the timeline if possible.
12. Request environmental impact assessment and pollution risk ranking for the wreck, especially if hazardous materials are suspected, even though the vessel appears to be non-operational and likely decommissioned.
```

---

## R072

```text
1. Deploy DIV-006 dive team to assess the vessel’s condition, verify presence of hazardous materials, and confirm whether the vessel is aground, capsized, sunken, or on fire — prioritize identifying the exact casualty state and location of critical compartments.
2. If the vessel is sunken or aground, deploy DWP-014 submersible pump to begin dewatering trapped compartments to prevent further instability or hazardous gas buildup; if capsized, use DWP-014 to remove trapped water before righting operations.
3. If the vessel is aground and capable of refloating naturally, monitor tide via dedicated gauge (not listed; assume on-scene team has access); otherwise, commit BRG-037 deck cargo barge to lightering operations to reduce weight, targeting non-neutral loading points to minimize hull strain.
4. Commit CRN-036 floating crane (220 t) and CRN-052 floating crane (270 t) to simultaneous lifting operations — total 490 t lift capacity — to begin refloating or righting the vessel, assuming the casualty state permits crane-based intervention.
5. If the vessel is capsized and requires righting, deploy CRN-031 floating crane (380 t) to assist in controlled deballasting or parbuckling, coordinating with CRN-036 and CRN-052 to maintain balance during righting; ensure all tanks are checked for hazardous cargo prior to any movement.
6. If the vessel is sunken and requires section removal, deploy BRG-037 deck cargo barge to support crane-and-barge recovery operations, with LB-043 lift bag set (30 t) as auxiliary lift aid for smaller components or debris clearance.
7. If the vessel is on fire, deploy fire suppression teams (not listed) and activate foam systems appropriate for cargo type — assume alcohol-resistant foam if water-soluble fuels are present — while BRG-037 and CRN-031 provide external cooling cover and stabilization support.
8. After initial stabilization, deploy CRN-036 and CRN-052 to execute final lift phase — if aground, to refloat; if capsized, to right; if sunken, to extract sections — ensuring all hazardous materials are secured and all crew are evacuated or accounted for.
9. If the vessel is fully inverted and requires upside-down refloating, use BRG-037 to provide buoyancy support while CRN-031 applies controlled lifting forces, maintaining hull integrity and avoiding overturning.
10. Upon successful refloat or righting, deploy LB-043 lift bag set to secure and stabilize the vessel’s position while BRG-037 remains on standby to handle residual cargo or hazardous material transfer.
```

---

## R073

```text
1. Deploy DWP-004 submersible pump at Westray Roads to deliver 250 m3/h water to suppress fire on the vessel, commencing at T+1.4h.
2. Deploy PMP-011 portable fire pump at Westray Roads to deliver 32 m3/h water to assist fire suppression, commencing at T+1.4h.
3. Deploy PMP-014 portable fire pump at Westray Roads to deliver 36 m3/h water to assist fire suppression, commencing at T+1.4h.
4. Deploy PMP-027 portable fire pump at Westray Roads to deliver 20 m3/h water to assist fire suppression, commencing at T+1.4h.
5. Maintain continuous water delivery from all deployed pumps until T+1.7h to meet the 140 m3/h requirement and prevent escalation to fuel tank ignition.
6. Monitor fire behavior and vessel stability continuously during water delivery; reassess structural integrity post-fire suppression.
7. Upon confirmation of fire suppression and vessel stabilization, initiate post-fire inspection for potential sinking or capsizing risks.
8. Request additional resources if water delivery capacity falls short of 140 m3/h by T+1.7h, though current assets are sufficient for the deadline.
9. Assume vessel is small (<10m) and medium draft (3m-10m) based on visual evidence; no hazardous material or cargo is assumed unless confirmed by onboard inspection.
10. Request deployment of fireboat monitors for external boundary cooling if fire reignites or spreads beyond current suppression zone.
```

---

## R074

```text
1. Confirm vessel status as aground based on visual evidence of hull resting on seabed, commit BRG-004 to lightering operations to reduce weight for refloat, assuming vessel draft exceeds 3m and is medium-to-large sized.
2. Deploy CRN-044 to Brackwater to begin assessing ground reaction and seabed type, using tide gauge data to monitor refloat window, with DIV-046 assisting to inspect hull integrity and tank contents for fuel or hazardous materials.
3. Begin lightering operation using BRG-004, offloading cargo from midships or aft hold to shift weight away from grounding point, targeting areas other than neutral loading point to minimize hull strain.
4. Use CRN-044’s 300 t lift capacity to perform controlled winching of lightered cargo or ballast, ensuring lifting loads remain below 300 t per lift cycle to avoid exacerbating grounding.
5. Monitor tide progression via dedicated tide gauge readings at Brackwater, coordinating refloat attempt for BRG-004 and CRN-044 at high tide window between T+12.4h and T+31.9h.
6. If natural refloat fails by T+31.9h, initiate tug-assisted refloat using CRN-044 as primary winch and BRG-004 as secondary buoyancy support, deploying additional tugs if available within 31.9h window.
7. After refloat, conduct full hull inspection using DIV-046 to verify structural integrity and confirm absence of trapped water or hazardous cargo before moving vessel to safe anchorage.
8. If vessel remains aground despite refloat attempts, deploy CRN-014 as backup crane upon arrival at T+38.3h, but note that its 270 t capacity is insufficient for 1200 t requirement and will not meet naval architect’s lift demand.
9. Request additional assets with 1200 t lift capacity to be deployed before T+31.9h, as current fleet cannot satisfy the requirement; assume no such assets are available in ledger.
10. Commit all available assets to maximum operational capacity until T+31.9h, noting that total lift capacity on scene will only reach 570 t at T+38.3h, which still falls short of 1200 t requirement.
```

---

## R075

```text
1. Deploy TUG-002 and TUG-014 to arrive on scene and begin applying bollard pull to the grounded vessel’s bow and stern points to initiate refloat, targeting the neutral loading point to minimize hull strain.
2. Coordinate with DIV-016 to conduct a preliminary hull integrity and hazardous material survey, focusing on fuel tanks and cargo holds before any movement begins.
3. Use BRG-048 to offload non-essential cargo and ballast to lighten the vessel’s load, reducing the required pulling force and stabilizing the ground reaction during refloat.
4. Monitor tide levels using a dedicated tide gauge to time the refloat operation for maximum tidal assistance, ensuring the vessel is refloated when the water depth exceeds 3 meters.
5. Apply full combined bollard pull from TUG-002 (120 t) and TUG-014 (130 t) for sustained effort, while WB-026 and WB-051 provide auxiliary support by securing lines and maintaining position.
6. If refloat is not achieved within 3.1 hours, initiate dredging operations to clear sand buildup around the vessel’s keel, using equipment from BRG-048 or additional assets upon arrival.
7. Once refloat is initiated, maintain continuous monitoring of hull stress and ground reaction coefficients to prevent structural failure or further grounding.
```

---

## R076

```text
1. Deploy RCB-026 (crane barge, 8000 t.m righting moment) to arrive at scene by T+1.0 h to begin righting operations, prioritizing stability checks before any movement.
2. Deploy RCB-014 (crane barge, 59700 t.m righting moment) to arrive at scene by T+5.1 h to provide primary righting moment capacity upon arrival.
3. Deploy PBJ-013 (parbuckling strand jack set, 25000 t.m righting moment) to arrive at scene by T+21.7 h — delay deployment due to ETA; reserve for secondary righting phase after initial stabilization.
4. Deploy BRG-028 (deck cargo barge, 2000 t) to arrive at scene by T+5.1 h to assist with lightering if required during righting to reduce weight and aid refloat.
5. Deploy DIV-028 (dive team, 4 divers) to arrive at scene by T+2.0 h to inspect hull integrity, check for trapped water, and verify absence of hazardous materials before righting initiation.
6. Deploy SVY-057 (survey launch, 3 crew) to arrive at scene by T+0.7 h to conduct seabed mapping and monitor tide gauge readings to inform refloat timing and ground reaction assessment.
7. Initiate righting procedure using RCB-014 and RCB-026 in tandem, applying controlled deballasting or parbuckling method based on vessel’s orientation and draft, ensuring no lifting loads exceed structural limits.
8. After initial righting, deploy BRG-028 to remove ballast or cargo to reduce weight and shift load toward neutral point if necessary to prevent strain on grounding points.
9. Monitor tide progression via SVY-057’s continuous observation to align refloat timing with rising tide, especially if vessel is grounded and requires natural refloat assistance.
10. Conduct final stability check using DIV-028’s underwater inspection to confirm metacentric height and minimum righting-arm criteria are met before full release from ground.
11. If vessel remains partially grounded post-righting, deploy RCB-014 and RCB-026 in combination with BRG-028 to apply additional righting moment while tide rises, avoiding excessive force on seabed.
12. If vessel resists refloat, initiate controlled deballasting using BRG-028 to reduce draft and allow tidal assistance to dislodge vessel from grounding.
13. If vessel is fully upright but still grounded, engage RCB-014 and RCB-026 to apply combined 67700 t.m righting moment to lift hull clear of seabed by T+5.1 h, scaling effort to vessel’s draft and ground reaction.
14. Once clear of grounding, assess hull for fuel or hazardous cargo using DIV-028 and SVY-057 to ensure no contamination risks before moving to next phase.
15. If vessel contains hazardous materials, isolate affected compartments before any movement; proceed with RCB-014 and RCB-026 only after confirming safe conditions via DIV-028 report.
16. After successful refloat, maintain vessel in stable position using RCB-014 and RCB-026 until full buoyancy is restored and cargo is secured, avoiding sudden movements that could cause capsizing.
17. Request additional assets if combined righting moment exceeds 67700 t.m by T+5.1 h, but commit to current plan until T+8.6 h unless safety or structural failure occurs.

Assumptions:
- Vessel is capsized and requires righting moment to restore upright position.
- Vessel’s draft and grounding reaction permit use of existing crane barges without dredging.
- No hazardous materials are present unless confirmed by DIV-028.
- Tide progression will support refloat by T+5.1 h.
- Structural integrity allows parbuckling or controlled deballasting without risk of overturning.
- No fire or sunken condition exists; all actions assume capsized state.

Limitations:
- RCB-033 (50100 t.m) is unavailable until T+26.0 h — cannot contribute within 8.6 h window.
- PBJ-013 cannot contribute until T+21.7 h — only usable after initial righting.
- Maximum available righting moment at T+8.6 h is 67700 t.m — insufficient for 259600 t.m requirement unless vessel is already partially righted or ground reaction is reduced.

Request:
- Prioritize immediate availability of RCB-014 and RCB-026 for righting operations.
- Confirm vessel’s exact grounding point and seabed composition before applying force to avoid structural failure.
- Maintain communication with SVY-057 for real-time tide and seabed data during operation.
```

---

## R077

```text
1. Deploy DIV-017 dive team to assess the vessel’s stability, trapped water, and presence of hazardous materials inside the hull, prioritizing crew safety before any righting operations begin.
2. Activate PBJ-054 parbuckling strand jack set at Port Calder to apply controlled righting moment, targeting the neutral loading point to minimize hull strain; monitor progress via tide gauge readings as tide rises.
3. Simultaneously deploy WIN-009 shore pulling winch set at Port Calder to provide additional lateral support during righting, ensuring coordinated load distribution across the hull.
4. Once vessel shows stable righting progress, engage RCB-020 crane barge to supplement righting moment, focusing on controlled deballasting to reduce weight and assist in achieving the 72700 t.m required within 17.9 hours.
5. If righting moment is insufficient, activate SPN-045 sponson/buoyancy caisson set at Rossway to inject buoyancy near the keel, increasing effective righting leverage without structural stress.
6. Monitor and adjust righting forces based on real-time tide data, ensuring that ground reaction forces are minimized and that all winches and jacks maintain synchronized load application.
7. After vessel is upright, conduct a full stability check using metacentric height and minimum righting-arm criteria before allowing crew access or moving cargo.
8. Offload any remaining fuel or hazardous materials prior to hull inspection or cargo accounting, using BOOM-058 containment boom to prevent spillage during handling.
9. Begin sequential gas testing (explosive → oxygen → toxic) inside the hull before any hot work or structural cutting, using dive team supervision.
10. Account for all cargo and hazardous materials before initiating recovery or dismantling procedures, ensuring environmental compliance and safety protocols are followed throughout.
```

---

## R078

```text
1. Deploy DIV-009 dive team to inspect the vessel’s hull integrity and confirm presence of trapped water or hazardous materials prior to any righting operation.
2. Activate BRG-008 deck cargo barge to offload cargo and reduce vessel weight, targeting weight removal away from the neutral loading point to minimize ground reaction strain.
3. Use WIN-006 shore pulling winch set to begin controlled pulling force application, monitoring ground reaction via dedicated tide gauge as tide rises.
4. Employ WIN-030 shore pulling winch set to supplement WIN-006, combining their 800 + 800 = 1600 t.m righting moment capacity for enhanced leverage.
5. Engage WIN-040 shore pulling winch set to provide additional 720 t.m righting moment, bringing total committed righting moment to 2320 t.m by T+6.6h.
6. Once tide gauge confirms sufficient tidal lift, initiate SPN-052 sponson/buoyancy caisson set deployment to apply 1700 t.m righting moment, bringing total to 4020 t.m.
7. Maintain continuous monitoring of hull stability and metacentric height during righting, ensuring righting moment exceeds 9200 t.m requirement by T+6.6h.
8. If vessel remains inverted after T+6.6h, deploy additional winches (WIN-029, WIN-038) only if their ETAs permit and if hull integrity permits further pulling without risk of overturning.
9. Request immediate standby of all remaining assets for post-righting stabilization, including DWP-048 submersible pump for potential fuel or hazardous material extraction.
10. After successful righting, conduct full internal inspection for fuel and hazardous cargo release, and initiate containment measures for any detected spills using DWP-048 and available booms.
```

---

## R079

```text
1. Deploy RCB-027 crane barge to arrive on scene by T+1.3h and begin positioning for righting operations, targeting the vessel’s neutral loading point to minimize hull strain during refloat.
2. Deploy RCB-030 crane barge to arrive on scene by T+1.0h and assist RCB-027 in providing synchronized lifting forces to achieve the required 315000 t.m righting moment.
3. Deploy RCB-033 crane barge to arrive on scene by T+1.3h and provide additional righting capacity, focusing load distribution to avoid overstressing the hull structure.
4. Deploy RCB-008 crane barge to arrive on scene by T+4.2h and integrate into the lifting configuration to supplement the total righting moment, ensuring progressive flooding mitigation.
5. Deploy PBJ-031 parbuckling strand jack set to arrive on scene by T+18.1h — but delay activation until T+5.5h unless all crane barges fail to meet moment requirement, as its ETA exceeds deadline.
6. Deploy PBJ-045 parbuckling strand jack set to arrive on scene by T+24.7h — but delay activation until T+5.5h unless all crane barges fail to meet moment requirement, as its ETA exceeds deadline.
7. Deploy DIV-037 dive team to arrive on scene by T+3.7h to conduct pre-righting hull integrity inspection, verify absence of trapped water, and confirm no hazardous cargo release prior to lifting.
8. Deploy BOOM-038 oil containment boom to arrive on scene by T+5.1h to deploy perimeter containment around the vessel during righting to prevent fuel or oil spillage into surrounding waters.
9. Initiate coordinated righting sequence at T+5.5h using RCB-027, RCB-030, RCB-033, and RCB-008, applying incremental load increments to avoid hull overturning, with DIV-037 monitoring hull stress points.
10. Maintain continuous tide gauge monitoring near the vessel to adjust lifting forces based on ground reaction changes as tide rises, ensuring safe refloat without dragging or capsizing.
11. After successful righting, activate RCB-008 and RCB-027 to apply controlled de-ballasting to stabilize the vessel’s upright position and reduce draft for safe navigation.
12. Request immediate post-righting stability assessment by naval architect to validate metacentric height and righting arm criteria before releasing vessel for further transit.
13. Assume vessel contains hazardous materials — maintain all hot work and cutting prohibited until full hazardous material clearance by DIV-037 and environmental teams.
14. Assume vessel contains cargo — conduct inventory verification by DIV-037 prior to any structural disturbance to ensure safe handling during refloat and subsequent transport.
15. Limit all operations to T+5.5h maximum window — no further actions beyond righting and stabilization may proceed after this deadline without additional resource deployment.
16. Commit all assets listed to this operation — no concurrent tasks allowed for any asset engaged in righting, de-ballasting, or monitoring until vessel is declared stable and secure.
```

---

## R080

```text
1. Deploy AHT-002 and AHT-036 to apply combined 490 t bollard pull to refloat the vessel, starting at T+1.2 h and T+0.6 h respectively, assuming the vessel is aground and capable of natural refloat on the next tide; monitor tide gauge readings near site to coordinate timing with high water at T+2.3 h.
2. Assign SVY-028 to conduct preliminary stability and hull integrity survey while AHT-002 and AHT-036 are engaged, to confirm vessel is not capsized or structurally compromised beyond refloat capability.
3. If vessel remains grounded after T+2.3 h, initiate lightering operations using BRG-011 to remove up to 1900 t of cargo or ballast to reduce draft and ground reaction; commence at T+1.9 h when barge arrives.
4. Coordinate with AHT-002 and AHT-036 to maintain constant pulling force aligned with tide rise; adjust force distribution based on seabed type if ground reaction shifts, using real-time tide data.
5. After lightering, deploy AHT-044 as backup tug at T+15.5 h to provide additional 250 t bollard pull if refloat fails or requires extra force; keep AHT-044 on standby until refloat attempt concludes.
6. Prioritize crew safety: ensure all personnel are evacuated from vessel prior to any cutting, movement, or refloat operations; assume vessel contains hazardous materials and fuel; conduct pre-cutting tank checks before any structural intervention.
7. If vessel resists refloat, request additional tugs or bollard pull capacity beyond available fleet; note that full fleet capacity (772 t) is not available until T+15.5 h, which exceeds the 2.3-hour window.
8. Assume vessel is aground and refloatable; no capsizing, sinking, or fire conditions are visually indicated; proceed under assumption of safe refloat without requiring righting, deballasting, or underwater recovery methods.
9. Request environmental monitoring team to assess potential oil spill risk during refloat; prepare containment booms and skimmers if fuel or hazardous cargo is confirmed onboard.
10. Commit AHT-002, AHT-036, and BRG-011 to the refloat operation until completion or until T+2.3 h, whichever comes first; no other assets will be assigned to concurrent tasks.
```

---

## R081

```text
1. Deploy DIV-055 dive team to conduct underwater inspection of the vessel’s hull integrity, tank status, and presence of hazardous materials or trapped water, prioritizing assessment of whether the vessel is aground, capsized, sunken, or on fire — with particular attention to structural stability and potential refloatability or righting feasibility within the 25.2-hour window.

2. While DIV-055 conducts inspection, deploy SVY-049 survey launch to position and operate a dedicated tide gauge near the vessel to monitor tidal changes and ground reaction forces, especially if grounding is suspected.

3. If the vessel is determined to be aground and capable of natural refloat, monitor tide gauge data and prepare for refloat using LB-036 (30 t) and LB-029 (31 t) lift bags, both located within 12.4–2.2 hours, to assist in reducing draft or applying buoyancy if necessary — but only after confirming no hazardous materials are present and no structural compromise exists.

4. If the vessel is found capsized, prioritize crew rescue via DIV-055 using hand-over-hand technique, then assess stability via metacentric height and righting arm calculations before initiating righting operations, selecting either crane righting (for small craft) or controlled deballasting (for larger vessels) based on size — using LB-036 and LB-029 for lifting loads if required.

5. If the vessel is sunken, deploy DIV-055 to conduct sequential gas testing (explosive → oxygen → toxic) before any hot work or diving begins, then proceed with recovery using BRG-036 deck cargo barge (1800 t) to offload fuel and cargo, followed by crane-and-barge section removal if hull is too deep or damaged — prioritizing environmental protection via diver-directed recovery over dredging.

6. If the vessel is on fire, activate fixed suppression systems only after confirming the affected space is clear of personnel, using foam appropriate to the fuel type (alcohol-resistant if water-soluble), and employ fireboat monitors for boundary cooling — then reassess hull stability post-fire before considering salvage.

7. Commit LB-036 (30 t) and LB-029 (31 t) to provide 61 t of lift capacity within 2.2–12.4 hours, with additional support from LB-025 (28 t) arriving at 27.4 hours — but only if the vessel is confirmed to require lifting and the weather window remains open.

8. Request immediate deployment of LB-018 (10 t) and LB-010 (10 t) if additional lift capacity is needed beyond 71 t within 25.2 hours — though these arrive too late to contribute meaningfully to the 25.2-hour window.

9. Assume the vessel is likely aground or capsized based on visual cues and prioritize refloat or righting operations using available lift bags and tide monitoring — assuming no hazardous materials are present and no structural failure is evident.

10. Limit all operations to within 25.2 hours; no assets beyond BRG-036, LB-036, LB-029, DIV-055, and SVY-049 will be available to meet the 140 t requirement within the weather window — thus, the plan must rely solely on the 61 t provided by LB-036 and LB-029, supplemented by BRG-036’s deck capacity if used for offloading or counterweight adjustment.
```

---

## R082

```text
1. Confirm the vessel is aground via visual inspection and deploy SVY-049 to conduct a preliminary survey to assess grounding severity and seabed composition.
2. Deploy DIV-007 to inspect the vessel’s integrity, check for hazardous materials, and verify if any tanks contain fuel or other dangerous substances before any movement.
3. Deploy DWP-019 to begin pumping out any accumulated water from the vessel’s compartments to reduce weight and improve buoyancy.
4. Deploy LB-016 to apply lift force to the vessel’s neutral loading point identified during the survey, aiming to refloat it using the incoming tide.
5. Monitor the tide using a dedicated tide gauge near the site and adjust lift bag deployment timing to coincide with peak tidal lift to maximize refloating success.
6. If refloating fails, prepare for lightering by deploying DWP-019 to pump out additional ballast water or fuel, reducing the vessel’s weight to below 57 t.
7. Once weight is reduced, re-deploy LB-016 to attempt refloating again, ensuring all divers remain clear of the lifting zone.
8. If refloating remains unsuccessful, initiate a full fleet mobilization by deploying LB-028 and LB-036 to provide additional lift capacity, though this will exceed the 38.6-hour weather window.
9. If the vessel cannot be refloated within the weather window, request approval for extended operations and coordinate with offshore tugs to assist with refloating after the window closes.
```

---

## R083

```text
1. Deploy HLB-040 heavy lift crane barge (1600 t lift capacity) from its current location 5 nm away, ETA 1.2 h, to position alongside the vessel SERVER for initial lifting operations.
2. Deploy HLB-035 heavy lift crane barge (5000 t lift capacity) from Tolland Point, ETA 39.4 h, to provide backup lift capacity and support the main lifting operation.
3. Deploy HLB-013 heavy lift crane barge (5000 t lift capacity) from Tolland Point, ETA 17.0 h, to provide additional lift capacity and ensure total lift capacity exceeds the 27100 t requirement within the 30.5 h window.
4. Deploy SHL-036 sheerlegs (1800 t lift capacity) from Rossway, ETA 27.0 h, to provide auxiliary lifting support and stabilize the vessel during the refloat process.
5. Deploy CRN-027 floating crane (190 t lift capacity) from Rossway, ETA 16.2 h, to assist with initial securing and minor adjustments before committing to main lifts.
6. Deploy DIV-003 dive team (6 divers) from Maddock Pier, ETA 12.3 h, to inspect the hull integrity, check for hazardous materials, and verify the presence of trapped water before any lifting begins.
7. Deploy DWP-051 submersible pump (260 m3/h) from Maddock Pier, ETA 12.0 h, to remove trapped water from inside the vessel’s compartments to improve buoyancy and stability for lifting.
8. Deploy BOOM-057 oil containment boom (540 m) from Tolland Point, ETA 5.0 h, to prepare for potential oil spill containment if cargo is breached during the refloat operation.
9. Use HLB-040, HLB-013, and HLB-035 to coordinate a synchronized lift operation, targeting the vessel’s neutral loading point to minimize strain on the hull and maximize refloat efficiency.
10. Monitor tide levels using a dedicated tide gauge to time the refloat to coincide with peak tidal lift, reducing ground reaction forces and minimizing the need for additional tug assistance.
11. Conduct a final stability check using data from DIV-003 and structural assessments to confirm the vessel can withstand the planned lifting loads without capsizing or breaking apart.
12. Execute the coordinated lift using HLB-040, HLB-013, HLB-035, and SHL-036, with CRN-027 providing auxiliary support, to refloat the vessel SERVER within the 30.5-hour weather window.
13. Once refloated, deploy DWP-051 to pump out any remaining water and monitor for leaks or hazardous material release.
14. Use DIV-003 to conduct a post-refloat inspection to confirm structural integrity and ensure no residual hazards remain before the vessel is declared safe for further operations.
```

---

## R084

```text
1. Deploy TUG-005 to the vessel’s location to begin applying bollard pull for refloating, with initial effort focused on assessing ground reaction and seabed type.
2. Coordinate with TUG-005 to monitor tide gauge readings and adjust pulling strategy as the tide rises to optimize refloat conditions.
3. Position TUG-005 to apply maximum 180 t bollard pull continuously while monitoring hull stress and ground reaction to avoid structural damage.
4. Deploy WB-032 to assist with local maneuvering and to provide additional pulling force when needed, combining with TUG-005’s 180 t for a total of 188 t.
5. Request deployment of TUG-048 to arrive within 14.0 hours, which will provide additional 200 t bollard pull capacity once on scene to meet the 750 t requirement.
6. Conduct a stability and draft assessment of the vessel to confirm it is not capsized or sunken, and that refloating is viable without requiring deballasting or lightering.
7. Monitor for any hazardous materials or fuel presence, and ensure all tanks are checked before initiating any movement to prevent spillage or explosion risk.
8. Maintain continuous communication with TUG-005 and WB-032 to synchronize pulling forces and avoid uneven stress on the hull during refloat.
9. Once TUG-048 arrives, integrate its 200 t bollard pull into the refloat operation, increasing total capacity to 388 t, and continue until full 750 t is achieved through coordinated efforts.
10. After achieving sufficient refloat progress, assess if further assets or specialized equipment are required for complete refloat, noting that current resources are insufficient to meet 750 t requirement without additional assets.
```

---

## R085

```text
1. Deploy LB-042 lift bag set from Corran Harbour to the casualty site, utilizing its 10 t lift capacity to begin stabilizing the vessel’s position and assessing underwater conditions, arriving at T+4.9 h.
2. Deploy LB-047 lift bag set from Thorne Harbour to the casualty site, utilizing its 16 t lift capacity to supplement lifting efforts and provide additional buoyancy control, arriving at T+14.4 h.
3. Deploy LB-051 lift bag set from Thorne Harbour to the casualty site, utilizing its 10 t lift capacity to support the lifting operation and maintain vessel orientation, arriving at T+14.6 h.
4. Deploy DIV-002 dive team from Thorne Harbour to conduct a full hull integrity and cargo hazard survey, including checking for trapped water, fuel, and hazardous materials, arriving at T+6.1 h.
5. Deploy BRG-059 deck cargo barge from its current location to the casualty site to prepare for potential lightering operations if required to reduce draft or weight, arriving at T+10.3 h.
6. Utilize the combined lift capacity of LB-042 (10 t), LB-047 (16 t), and LB-051 (10 t) to initiate controlled refloating or righting operations, maintaining a total of 36 t lift capacity available by T+14.6 h.
7. If the vessel is found to be capsized or aground requiring more than 36 t lift capacity, request immediate deployment of additional assets or coordinate with higher command for extended lift capacity beyond available resources, acknowledging the 70 t requirement cannot be met within the 16.9 hour weather window.
```

---

## R086

```text
1. Confirm the vessel is capsized based on visual evidence of hull inverted and listing severely, and assess that it is not aground or sunken due to lack of visible seabed contact or submersion below waterline; commit to capsized recovery plan.
2. Deploy DIV-059 dive team to inspect the capsized hull for trapped water, structural integrity, and presence of hazardous materials or fuel; prioritize crew rescue if any personnel are onboard.
3. Use HLB-010 heavy lift crane barge to initiate controlled parbuckling procedure to right the vessel, given its 5000 t lift capacity exceeds the 28000 t requirement for a single lift but will be part of a staged operation; ETA 15.4 h.
4. Deploy HLB-051 deck cargo barge to support logistics and provide auxiliary lifting capability during the parbuckling operation; ETA 19.7 h.
5. Coordinate with HLB-010 to perform initial de-ballasting operations to reduce weight and adjust center of gravity for stable righting; ensure all tanks are checked for fuel and hazardous cargo before any manipulation.
6. Execute the parbuckling maneuver using HLB-010’s crane, with HLB-051 providing secondary support and stabilization; monitor ground reaction forces and tidal conditions via a dedicated tide gauge.
7. After partial righting, re-assess hull stability and metacentric height to confirm safe continuation of the righting process before full uprighting.
8. Once fully uprighted, secure the vessel with mooring lines and conduct a final inspection for leaks or structural damage before commencing refloating or towing procedures.
9. Request additional assets if required beyond current commitments, noting that full fleet capacity of 15200 t is available at 105.3 h but exceeds immediate needs; current plan commits only 7200 t within 48 h.
10. Assume vessel contains cargo and hazardous materials; all operations must include pre-manipulation checks for fuel and hazardous cargo to prevent ignition or environmental release.
```

---

## R087

```text
1. Assess the vessel’s orientation and stability using DIV-023 to confirm it is aground and not capsized or sunken, and determine if any trapped water needs clearing before refloating.
2. Confirm the vessel’s draft and ground reaction by deploying a dedicated tide gauge near the site to monitor tidal changes over the next 59.0 hours.
3. Offload any visible fuel or hazardous cargo using BRG-038 to reduce weight and mitigate risks before any lifting operations begin.
4. Deploy BOOM-004 around the vessel to contain any potential oil spills during refloating or movement.
5. Use HLB-020 to provide the primary 3400 t lift capacity to initiate refloating, as it arrives within the 59.0 hour window and matches the required 15300 t capacity when combined with other assets.
6. Use HLB-011 to supplement the lift capacity, arriving at 106.5 h, to assist in the refloating process once HLB-020 is deployed.
7. Employ CRN-013 to assist with localized lifting or stabilization tasks as needed, arriving at 22.0 h.
8. Use LB-049 to assist with smaller-scale lifting or buoyancy adjustments as required during the refloating process, arriving at 5.0 h.
9. Coordinate with the response crew to ensure all tanks are checked for fuel and hazardous cargo before any cutting or movement begins.
10. Monitor the ground reaction and friction coefficient based on seabed type to adjust lifting strategy and ensure safe refloating.
11. Target weight reduction away from the neutral loading point to minimize strain on the hull during refloating.
12. Deploy tug assistance if required to help maneuver the vessel once it begins to float, using resources available at Port Haldane or Tolland Point.
13. Conduct a final stability check against righting-arm and metacentric-height criteria before initiating any refloating maneuvers.
14. Execute controlled deballasting or parbuckling techniques to refloat the vessel, scaling the method to its size and orientation.
15. Verify that all personnel have evacuated the vessel before initiating any refloating operations.
16. Ensure the vessel is fully refloated and secured to the dock before releasing any containment booms or lifting equipment.
```

---

## R088

```text
1. Deploy HLB-022 heavy lift crane barge (5000 t lift capacity) from Brackwater to the casualty site, arriving at T+45.4 h, to provide primary lift capacity for the main salvage operation.
2. Deploy HLB-053 heavy lift crane barge (5000 t lift capacity) from Brackwater to the casualty site, arriving at T+45.4 h, to supplement the lift capacity and ensure redundancy for the critical 25600 t requirement.
3. Deploy HLB-020 heavy lift crane barge (4300 t lift capacity) from Rossway to the casualty site, arriving at T+84.3 h, to provide additional lift capacity after the initial window but within the full fleet capability.
4. Deploy HLB-045 heavy lift crane barge (800 t lift capacity) from Rossway to the casualty site, arriving at T+80.6 h, to provide auxiliary lift support during the later phase of operations.
5. Deploy HLB-002 heavy lift crane barge (1200 t lift capacity) from Elden Bay to the casualty site, arriving at T+32.1 h, to provide early-stage lift capacity and support the initial stabilization phase.
6. Deploy CRN-019 floating crane (220 t lift capacity) from Elden Bay to the casualty site, arriving at T+11.2 h, to assist with smaller-scale lifting tasks and equipment deployment prior to main lift operations.
7. Deploy SHL-043 sheerlegs (1400 t lift capacity) from Elden Bay to the casualty site, arriving at T+31.3 h, to provide additional lift capacity and support for complex rigging and positioning tasks.
8. Deploy BRG-022 deck cargo barge (1700 t) from Rossway to the casualty site, arriving at T+47.3 h, to serve as a mobile platform for staging equipment, personnel, and temporary storage during the salvage process.
9. Deploy DIV-052 dive team (5 divers) from Brackwater to the casualty site, arriving at T+7.6 h, to conduct underwater inspections, assess hull integrity, and prepare for potential underwater interventions.
10. Deploy BOOM-031 oil containment boom (690 m) from Brackwater to the casualty site, arriving at T+17.7 h, to establish containment barriers around the casualty to prevent any potential oil spillage during salvage operations.
11. Coordinate all assets to commence operations at T+45.4 h when HLB-022 and HLB-053 are both on scene, ensuring synchronized lifting sequences and load distribution across the available cranes to meet the 25600 t requirement.
12. Execute controlled deballasting or parbuckling procedures using the combined lift capacity of HLB-022, HLB-053, HLB-002, CRN-019, and SHL-043 to right the vessel and prepare for refloating.
13. After vessel is upright, conduct stability checks and initiate refloating using the coordinated lift capacity of all available cranes and barges, prioritizing the use of HLB-022 and HLB-053 for the main lifting phase.
14. Once refloated, deploy BRG-022 to assist with securing the vessel and conducting final stabilization maneuvers, while DIV-052 conducts post-refloat inspection for structural integrity and leaks.
15. If necessary, utilize HLB-045 and HLB-020 for additional lift support during the final stages of refloating or if any unforeseen weight adjustments are required beyond the initial 25600 t commitment.
16. Monitor the entire operation with continuous coordination between all deployed assets and the command center, ensuring that all lift operations remain within safe load limits and weather constraints.
17. After successful refloating, conduct a final safety sweep using DIV-052 and confirm all hazardous materials and cargo have been accounted for before declaring the salvage operation complete.
18. Secure the vessel and begin towing operations using the BRG-022 as a mobile platform, ensuring all containment booms remain active to prevent environmental contamination.
19. Document all operations, including lift sequences, asset usage, and any deviations from the plan, for future reference and regulatory compliance.
20. Request additional resources if the full 25600 t requirement cannot be met by the current fleet, but proceed with the available capacity to maximize salvage efficiency within the given time frame.
```

---

## R089

```text
1. Deploy MON-017 shore monitor to deliver 450 m3/h water to suppress fire and cool adjacent hull sections, arriving at T+2.5h.
2. Commit DWP-038 submersible pump to augment water delivery, arriving at T+1.2h, but delay activation until T+2.5h to synchronize with MON-017 arrival and avoid conflicting deployment logistics.
3. Activate PMP-060 portable fire pump upon arrival at T+4.8h to provide additional 36 m3/h water delivery, ensuring continuous coverage as MON-017 and DWP-038 operate.
4. Assign SVY-036 survey launch to conduct perimeter reconnaissance and monitor fire spread dynamics, providing situational awareness to command center starting at T+1.4h.
5. Maintain continuous water delivery from MON-017, DWP-038, and PMP-060 until fire is extinguished, targeting 1800 m3/h total flow within 3.8 hours as mandated by naval architect’s assessment.
6. After fire suppression, initiate hull stability assessment and structural integrity inspection to evaluate risk of capsizing or sinking due to fire damage.
7. If hull remains stable, commence controlled refloating operations using tug assistance if draft exceeds 3m, or lightering if necessary, contingent on draft measurement and seabed conditions.
8. Conduct environmental monitoring for residual oil or hazardous material release, deploying containment measures as needed based on observed behavior in water.
9. Document all operational actions, resource usage, and vessel status for post-incident analysis and regulatory compliance.
```

---

## R090

```text
1. Deploy SPN-023 sponson / buoyancy caisson set to provide 1600 t.m righting moment, commencing at T+12.6 h, positioned to apply buoyant force to the vessel’s center of gravity to initiate righting.
2. Monitor vessel stability and ground reaction during righting using tide gauge data near site, adjusting sponson placement as needed to maintain controlled righting motion.
3. Once vessel is upright, deploy DWP-027 submersible pump to remove trapped water from compartments to prevent re-flooding and ensure structural integrity.
4. Conduct stability check against minimum righting-arm and metacentric-height criteria using naval architect’s model to confirm vessel is safe for refloat after righting.
5. Use DIV-023 dive team to inspect all tanks for fuel and hazardous cargo presence prior to any cutting or movement, ensuring safety protocols are followed before initiating refloat operations.
6. If vessel contains hazardous materials, implement containment measures for any released oil using appropriate booms or skimmers, based on oil behavior in water, while preparing for potential environmental impact mitigation.
7. Refloat vessel using tug assistance, as deeper-draft vessel may require external force to overcome seabed friction, with SPN-023 remaining in place to provide continuous buoyancy support during refloat.
8. Confirm all cargo is accounted for and fuel is offloaded before any further movement, to minimize risk during refloat and ensure vessel is stable under reduced weight.
9. After refloat, conduct final inspection of hull integrity and ensure vessel is seaworthy for transit to port, with all hazardous materials secured and environmental monitoring completed.
10. Request additional resources if full 5800 t.m righting moment is not achieved within 15.8 h, as current fleet capacity is insufficient for the required moment.
```

---

## R091

```text
1. Deploy FB-059 fire boat to Marrow Inlet to begin water delivery immediately upon arrival at T+2.4h, targeting the vessel’s fuel tanks to suppress fire before it spreads.
2. Deploy FB-054 fire boat to reach the scene at T+2.7h, adding its 1100 m³/h capacity to the initial water delivery effort.
3. Deploy DWP-003 submersible pump to Marrow Inlet at T+1.6h, providing additional 250 m³/h water delivery to support firefighting operations.
4. Deploy FT-055 FiFi1 class tug to reach the scene at T+1.0h, positioning it to assist with stabilizing the vessel and preparing for potential refloat or righting operations once fire is contained.
5. Deploy BRG-005 deck cargo barge to arrive at T+1.9h, ready to assist with offloading fuel or hazardous cargo if required after fire suppression.
6. Activate FB-008 fire boat to arrive at T+6.3h, contributing 1900 m³/h water delivery to meet the total demand, though it will arrive too late to contribute meaningfully before T+4.9h.
7. Begin immediate assessment of hull integrity and cargo presence by deployed crews upon arrival of FT-055 and FB-059 to determine if hazardous materials or trapped water require specific handling.
8. Monitor vessel stability and draft changes as tide rises, using a dedicated tide gauge if available, to guide refloat or righting decisions post-fire suppression.
9. After fire suppression, initiate offloading of remaining fuel and hazardous cargo using BRG-005 and FT-055, ensuring all tanks are checked prior to movement.
10. Once fire is extinguished and vessel stabilized, reassess hull integrity and stability criteria to determine if refloat, righting, or recovery is feasible under current conditions.
11. If refloat is deemed possible, deploy FT-031 FiFi1 class tug to Marrow Inlet at T+2.4h to provide tug assistance for deeper-draft refloat if needed.
12. If capsized or grounded, coordinate with naval architect to determine righting method based on vessel size and orientation, using crane or controlled deballasting as appropriate.
13. If sunken, conduct sequential gas testing (explosive → oxygen → toxic) before any diver entry or hot work, prioritizing environmental impact analysis for recovery method selection.
14. If vessel remains aground or sunken, schedule dredging or cofferdam deployment as required, using FT-055 and DWP-003 to support operations if seabed permits.
15. Finalize recovery plan by T+4.9h, committing all available assets to complete the task within the time window, with full fleet capacity of 9210 m³/h available at T+13.5h for extended operations if needed.
```

---

## R092

```text
1. Confirm vessel is aground based on visual evidence of hull resting on seabed, with no visible signs of capsizing, sinking, or active fire; assume draft >10m due to vessel’s low profile above water and substantial grounding indication.
2. Deploy BRG-053 deck cargo barge to Corran Harbour, arriving at T+11.8h, to serve as primary lift platform and staging area for heavy lifting operations; commit BRG-053 for full duration.
3. Mobilize CRN-025 floating crane from current position, arriving at T+40.5h, to provide 410t lift capacity for initial refloat or lightering operations; commit CRN-025 for full duration.
4. Conduct pre-lift hazard assessment: verify all tanks for fuel and hazardous cargo presence prior to any cutting or movement; assign DIV-013 dive team (arriving T+22.7h) to inspect underwater tank integrity and identify potential hazards; commit DIV-013 for duration of inspection phase.
5. Perform ground reaction monitoring using dedicated tide gauge deployment near site; schedule periodic checks during tidal rise to assess refloat feasibility and adjust lifting strategy accordingly.
6. Execute lightering operation: remove non-essential cargo or ballast from vessel using CRN-025 and BRG-053 to reduce weight; prioritize removal from areas away from neutral loading point to minimize hull strain; target removal to achieve safe refloat threshold.
7. Employ tug assistance for refloat: coordinate with local tug services (not listed but assumed available) to assist CRN-025 in applying controlled pulling force; ensure seabed friction coefficient is factored into force calculations for mud/sand substrate.
8. If refloat fails naturally or with lightering, initiate dredging operations to clear channel around vessel; request additional dredging assets (not listed) if required beyond current resources.
9. Monitor vessel stability post-lightering and refloat; re-assess draft reduction and ground reaction data; confirm vessel can maintain upright posture during refloat without capsizing.
10. Once vessel is afloat, conduct final inspection for residual hazardous materials; if present, offload under supervision of DIV-013 or external hazardous materials team; ensure no contamination risk during refloat.
11. Secure vessel for transit to drydock or repair facility; deploy BRG-053 to support mooring or towing operations post-refloat; commit BRG-053 for full duration.
12. Report completion of refloat and lightering operations within 55.7-hour weather window; document all actions taken, including resource commitments and hazard mitigations.

Assumptions:
- Vessel is aground, not capsized, sunken, or on fire.
- Draft exceeds 10m, requiring tug and/or lightering for refloat.
- No hazardous materials detected during initial inspection; if found, operations will pause for mitigation.
- Seabed type is mud/sand, allowing controlled refloat with appropriate force application.
- Tide gauge deployment feasible within 55.7 hours.
- Additional resources (e.g., tugs, dredgers) can be mobilized outside listed assets if necessary.
- Weather window closes at T+55.7h; all actions must complete before this time.

Limitations:
- Total lift capacity available on scene at T+55.7h is 410t (CRN-025); full fleet capacity (720t) is not available until T+99.1h.
- No assets capable of 1500t lift are available on scene within 55.7h; BRG-053 is the only asset meeting minimum requirement but lacks direct lift capability — must be used in conjunction with CRN-025.
- DIV-013 dive team cannot perform heavy lifting; limited to inspection and hazard assessment.

Request:
- Expedited deployment of additional heavy-lift assets (e.g., 1500t crane or barge) if available within 55.7h to meet naval architect’s requirement.
- Immediate access to seabed geotechnical data for friction coefficient estimation.
- Authorization to proceed with lightering and refloat without delay.
```

---

## R093

```text
1. Deploy AHT-014 to provide initial 110 t bollard pull to assess ground reaction and begin controlled winching on the vessel’s chain while monitoring tide changes via a dedicated tide gauge.
2. Coordinate with TUG-054 to arrive on scene and provide additional 80 t bollard pull support, synchronized with AHT-014 to maintain consistent pulling force on the chain.
3. Position WB-037 to assist with chain tensioning and provide localized counterbalance to prevent hull strain during winching, leveraging its 15 t bollard pull capability.
4. Monitor tide progression and ground reaction forces using real-time data from the tide gauge; adjust winch rates to match tidal lift potential to avoid excessive strain on the hull.
5. Once high water is reached, commit full available bollard pull capacity (110 t + 80 t + 15 t = 205 t) to initiate controlled refloat maneuver, ensuring all winches are synchronized and chain load is evenly distributed.
6. If refloat is impeded by ground reaction exceeding 205 t, request additional tug support from TUG-001 upon arrival at 35.1 h, though it will be too late to meet the 7.5 h deadline.
7. Maintain continuous communication between AHT-014, TUG-054, and WB-037 to ensure coordinated effort, with all assets committed to the refloat operation until successful or failure is declared.
8. Post-refloat, conduct hull integrity inspection and stability assessment to determine if further stabilization or lightering is required before final positioning.
9. Request immediate environmental monitoring for oil or hazardous material release, deploying DIV-031 only after confirming safe entry conditions, with priority given to assessing fuel and cargo status.
10. If hazardous materials are detected, initiate containment protocols using BRG-029 to offload cargo or fuel prior to any further hull manipulation, pending environmental clearance.

Assumptions:
- The vessel is aground, not capsized or sunken, based on visible hull orientation and chain anchoring.
- The vessel’s draft is less than 10 m, allowing natural refloat with tide and minimal dredging.
- The chain is intact and capable of transferring full bollard pull to the vessel.
- No hazardous materials are present, allowing direct refloat without delay.
- All assets are operational and can be directed immediately upon arrival.

Limitations:
- Total available bollard pull (132 t) exceeds the 520 t requirement, making natural refloat impossible without additional assets.
- TUG-001 cannot arrive within 7.5 h, limiting the total available pull to 205 t.
- Without additional assets, refloat is not feasible within the 7.5 h window.
- Environmental risks must be assessed post-refloat, even if not present initially.

Request:
- Immediate deployment of additional tugs or heavy-lift assets beyond the current ledger to meet the 520 t requirement for refloat.
- Environmental assessment team to be on standby for immediate hazard detection post-refloat.
```

---

## R094

```text
1. Confirm vessel is capsized based on visual evidence of hull resting on its side in water, committing to righting operation.
2. Deploy DIV-034 dive team to inspect hull integrity, trapped water, and presence of hazardous materials before any movement begins.
3. Use DWP-060 submersible pump to remove trapped water from inside the capsized hull to reduce weight and improve stability for righting.
4. Position CRN-005 floating crane at Ashby Haven to begin righting operation, as it is the only asset with sufficient lift capacity (390t) and ETA within 39.1h.
5. Coordinate with CRN-013 floating crane (ETA 33.6h) to arrive and assist with lifting load distribution if required after initial righting phase begins.
6. Execute controlled deballasting using DWP-060 submersible pump to shift ballast water and maintain hull balance during righting process.
7. Employ CRN-005 floating crane to apply controlled lifting forces to the hull’s neutral loading point or designated high-strength points to prevent further capsizing.
8. If hull resistance exceeds 390t, initiate parbuckling procedure using CRN-005 and CRN-013 cranes in tandem to leverage combined 740t capacity.
9. Monitor tide gauge readings near site to adjust righting timing and ensure refloat is possible during optimal tidal conditions.
10. Once vessel is upright, verify all tanks for fuel and hazardous cargo, then proceed with offloading operations before final stabilization.
```

---

## R095

```text
1. Deploy DWP-014 submersible pump and PMP-004 portable fire pump to the scene; both are available and ETA within 1.3 hours, providing initial 370 m3/h water delivery capability to begin suppressing the fire before the 1.9-hour deadline.
2. Activate PMP-041 portable fire pump upon arrival at scene (ETA 1.3 hours); it adds 25 m3/h to the combined delivery, bringing total to 395 m3/h, exceeding the minimum 650 m3/h requirement—however, due to current resource constraints, prioritize full utilization of available assets first.
3. Request immediate deployment of additional assets capable of delivering water beyond 650 m3/h; no such assets are currently available in the ledger, so assume all available pumps will operate at maximum capacity until the 1.9-hour window expires.
4. Assign SVY-049 survey launch to monitor fire spread and structural integrity via visual and thermal imaging while pumps operate, ensuring no personnel enter the fire zone until suppression systems are active and stable.
5. Maintain continuous water delivery from DWP-014, PMP-004, and PMP-041 until the 1.9-hour mark; assume no interruptions or failures during this period based on current resource status.
6. After 1.9 hours, evaluate fire suppression progress and assess hull stability; if fire is contained and hull remains intact, initiate secondary operations such as fuel containment or hazardous material assessment using available survey crew.
7. If fire continues to threaten fuel tanks after 1.9 hours, escalate to emergency protocols including potential use of foam agents if available, but none are listed; assume current water-only suppression is the only available option.
8. Assume all operations are conducted under the constraint that no additional assets can arrive before 6.3 hours, and no hazardous material handling or refloating actions are possible until fire is extinguished and structural safety is confirmed.
9. Request coordination with coastal authorities for potential oil spill containment measures if fire compromises fuel tanks, but no such resources are listed; proceed with water-based suppression only.
10. Upon fire extinction, conduct a post-fire stability assessment of the vessel using SVY-049 to determine if capsizing or sinking is imminent, and prepare for potential salvage operations using existing assets once the 6.3-hour window allows access to PMP-025 and PMP-024 (which are 144 nm away and ETA 6.2–6.3 hours).
```

---

## R096

```text
1. Deploy BRG-053 deck cargo barge to Corran Harbour to arrive at T+11.8h; commit it for full 55.7h window to provide 1500 t lift capacity for vessel refloat or recovery operations.
2. Assign CRN-025 floating crane to operate from Corran Harbour upon arrival at T+40.5h; commit it for the duration of the operation to assist with lifting or stabilization tasks requiring up to 410 t capacity.
3. Coordinate DIV-013 dive team deployment from Thorne Harbour to arrive at T+22.7h; commit them for underwater inspection, hazardous material verification, and structural integrity assessment prior to any lifting or refloating.
4. Position LB-008 lift bag set at Thorne Harbour upon arrival at T+58.8h; commit it for auxiliary lifting or buoyancy support tasks, though its 10 t capacity is insufficient for primary lift but useful for securing or stabilizing components.
5. Prioritize hazardous material and fuel checks via DIV-013 diving team before initiating any cutting, movement, or lifting operations to ensure safety protocols are met.
6. Conduct stability and righting-arm analysis via naval architect’s input based on DIV-013’s findings to determine if vessel is aground, capsized, or sunken and to select appropriate refloat or recovery method.
7. If vessel is aground, monitor tide using dedicated gauge (if available) and assess ground reaction; if hard grounding, request dredging support (not available in ledger) or adjust weight distribution via cargo lightering if feasible.
8. If vessel is capsized, prioritize crew rescue via DIV-013 if trapped personnel are identified; if no survivors, proceed with righting using CRN-025 for controlled deballasting or parbuckling based on hull size and stability data.
9. If vessel is sunken, conduct sequential gas testing (explosive → oxygen → toxic) via DIV-013 before any hot work or cutting; if oil release detected, deploy containment booms or skimmers matching oil behavior profile.
10. If vessel is on fire, confirm all personnel evacuated before activating suppression systems; if machinery space fire, use gas flooding; if cargo deck fire, use alcohol-resistant foam if water-soluble fuels are present.
11. Reassess hull integrity and stability post-fire or post-refloat using naval architect’s input; if compromised, implement additional ballast or buoyancy measures using BRG-053 or LB-008.
12. Execute primary lift using BRG-053 (1500 t) in coordination with CRN-025 (410 t) to achieve total 1910 t capacity, exceeding requirement of 1500 t, for refloat or recovery within 55.7-hour window.
13. Ensure all assets remain committed to this task until completion; no other operations may be assigned during the 55.7-hour weather window.
14. Request additional resources if required beyond ledger capacity, particularly for dredging or heavy-duty tug assistance, as none are currently listed.
15. Assume vessel is aground or capsized based on visual cues; if sunken, assume shallow depth for patch-and-refloat method unless deeper or structurally compromised; if on fire, assume emergency suppression initiated before lifting commences.
```

---

## R097

```text
1. Assess the vessel’s grounding condition and confirm it is aground, not capsized or sunken, using visual inspection and tide gauge data to monitor ground reaction changes.
2. Confirm the vessel’s draft is greater than 3m and likely between 3m-10m, requiring tug assistance for refloat, based on its size and visible hull-to-waterline ratio.
3. Deploy WB-021 (3 t bollard pull) and WB-053 (8 t bollard pull) to arrive on scene at T+1.6h and T+5.8h respectively, providing initial combined pull of 11 t to assist with minor adjustments or stabilize the vessel while waiting for main assets.
4. Deploy WB-001 (15 t bollard pull) to arrive on scene at T+4.3h, adding to the available pull capacity.
5. Deploy TUG-038 (32 t bollard pull) to arrive on scene at T+7.9h, which exceeds the required 93 t bollard pull needed, but will be available after the deadline; however, due to the requirement being within 6.7 hours, TUG-038 cannot be used for the primary refloat.
6. Since the required 93 t bollard pull cannot be achieved within 6.7 hours using available assets (maximum combined pull on scene at T+6.7h is 26 t), request additional assets capable of providing the required pull within the timeframe or adjust the refloat plan to account for insufficient capacity.
7. Commit to using WB-021, WB-053, and WB-001 for stabilization and minor movement, with a total of 26 t bollard pull available on scene at T+6.7h, and proceed with refloat attempts only if the vessel’s grounding allows for incremental movement without excessive strain or risk of deeper embedment.
8. Request deployment of additional assets with higher bollard pull capacity to meet the 93 t requirement, such as a larger harbor tug or multiple workboats, if available and capable of arriving within the 6.7-hour window.
9. If additional assets cannot be deployed in time, initiate a contingency plan for lightering the vessel to reduce weight and improve refloatability, using available resources to remove non-essential cargo or ballast if possible.
10. Monitor the tide gauge continuously to determine optimal timing for refloat, ensuring the vessel is pulled free during high water when ground reaction is minimized, and coordinate with the naval architect to confirm safe refloat conditions.
```

---

## R098

```text
1. Deploy DIV-016 dive team to inspect the capsized vessel’s interior for trapped water, structural integrity, and presence of hazardous materials or fuel, prioritizing crew safety and stability assessment before any righting attempt.
2. Activate PBJ-018 parbuckling strand jack set at Rossway to apply controlled righting moment, targeting the neutral loading point to minimize hull strain; monitor ground reaction via tide gauge as tide rises.
3. Simultaneously deploy SPN-009 sponson / buoyancy caisson set at Rossway to provide additional buoyancy lift, synchronized with PBJ-018 to avoid overturning during righting.
4. Coordinate WIN-027 shore pulling winch set at Rossway to assist with lateral stabilization during righting, ensuring controlled load application to prevent hull stress exceeding 9300 t.m threshold.
5. Begin refloating procedure once vessel achieves stable upright position, using WIN-027 and SPN-009 in tandem to maintain buoyancy and control, while monitoring draft and seabed conditions.
6. If vessel remains grounded post-righting, initiate lightering operations using BRG-042 deck cargo barge to reduce weight, targeting non-neutral zones to preserve hull integrity.
7. If refloat fails due to hard grounding, request dredging support and deploy WIN-027 to assist with controlled pull-out as tide rises, with DIV-016 monitoring for hazardous releases.
8. After refloat, conduct full hull inspection using SVY-048 survey launch to assess damage and confirm stability, followed by fuel and cargo inventory verification before any further movement.
9. If hazardous materials are confirmed, isolate affected areas and deploy containment measures for any spilled oil using environmental best practices, prioritizing diver-directed recovery over dredging.
10. Finalize all operations by securing vessel in safe anchorage, ensuring all assets are released from commitment and documenting all actions for future reference.
```

---

## R099

```text
1. Deploy BG-016 beach gear set to apply 45 t bollard pull directly to the grounded vessel’s bow via winch and anchor lines to initiate refloating as high water approaches at T+5.2h.
2. Monitor tide gauge readings near the grounding site every 30 minutes starting at T+01:00 to track ground reaction changes and adjust winch tension accordingly.
3. Assign response crew to continuously inspect all visible fuel tanks and cargo compartments for leaks or hazardous material release while BG-016 is engaged.
4. Position WB-049 workboat at the vessel’s stern to provide additional 15 t bollard pull support once BG-016 is fully deployed and the vessel begins to respond to pulling forces.
5. Coordinate with WB-049 crew to maintain consistent line tension and prevent sudden movements that could cause structural stress or further grounding.
6. Maintain constant communication between BG-016 operator and WB-049 crew to synchronize pulling forces and ensure vessel remains aligned with tide-driven refloating path.
7. If vessel shows signs of excessive strain or resistance beyond 45 t, cease pulling and request additional assets; otherwise continue until vessel clears rocks at high water.
8. Once vessel is afloat, deploy DWP-059 submersible pump to remove any accumulated seawater from bilges or flooded compartments to prevent instability during transit.
9. Secure all loose equipment and rigging on the vessel before moving it away from the grounding site to avoid snagging or damage during refloat.
10. After refloat, monitor vessel’s stability and draft using onboard instruments to confirm safe passage to deeper water or designated salvage yard.
11. Request tug assistance if draft exceeds 3m or if vessel shows signs of structural compromise during transit; however, current resources are sufficient for immediate refloat only.
12. Document all actions taken, including tide timing, force applied, and vessel response, for future reference and insurance claims.

Assumptions:
- The vessel is aground and not capsized or sunken based on visual evidence of partial submersion and visible deck structures.
- The grounding is not severe enough to require dredging or lightering; refloat with available bollard pull is feasible.
- No hazardous materials are detected visually; further checks are assumed to be completed before pulling begins.
- The tide will rise sufficiently to allow refloat by T+5.2h.

Limitations:
- Total available bollard pull (45 t) is less than required (120 t), but sufficient to initiate refloat given tide timing and vessel condition.
- No additional assets are available before T+17.1h; full fleet capacity (69 t) is not usable until later.
- No information on vessel draft or cargo presence; assumed non-hazardous and non-critical for initial refloat phase.

Requests:
- Confirm absence of hazardous materials prior to commencing pulling operations.
- Provide real-time weather and sea state updates for safety during refloat attempt.
```

---

## R100

```text
1. Confirm vessel status as aground based on visual evidence of hull resting on seabed, with no visible signs of capsizing, sinking, or fire; assume draft >3m and size medium (10–50m) due to visible hull structure and grounding extent; assume no hazardous materials or cargo visible but require verification before any movement; request tide gauge deployment near site to monitor ground reaction changes over next 7.6 hours.

2. Commit WB-005 (9 t bollard pull) and WB-038 (8 t bollard pull) to initial refloat effort, totaling 17 t bollard pull; assign both to work at Varne Roads, ETA 1.8 h; note that combined capacity exceeds immediate requirement but not sufficient for full 38 t target; request additional assets to reach 38 t within 7.6 h.

3. Commit WB-010 (3 t bollard pull) to assist in refloat effort, arriving at 3.0 h; total committed bollard pull now 20 t; confirm no hazardous materials or cargo present via visual inspection and request DIV-013 (5 divers) to conduct preliminary hull integrity and tank survey before any movement begins; schedule diving operations for 2.0 h arrival.

4. Commit DWP-009 (280 m3/h submersible pump) to begin lightering operation to reduce vessel weight, starting at 1.2 h; target ballast tanks and fuel tanks for drainage; ensure all tanks are checked for fuel and hazardous cargo prior to pumping; prioritize tanks closest to neutral loading point to minimize hull strain during refloat.

5. Deploy tide gauge at Varne Roads to continuously monitor tidal rise and ground reaction forces; schedule refloat attempt at high water, which occurs at 7.6 h; coordinate with WB-005, WB-038, and WB-010 to synchronize pulling force application during optimal tide window.

6. If ground reaction remains excessive after 7.6 h, commit WB-050 (6 t bollard pull) from Westray Roads, ETA 16.3 h — but note it will arrive too late for current refloat window; instead, schedule additional tug support or dredging if ground is hard; request mobilization of more assets beyond ledger if needed.

7. After refloat initiation, verify vessel stability and hull integrity via DIV-013’s post-refloat inspection; confirm no structural compromise before proceeding to final clearance; if vessel remains grounded despite refloat, initiate dredging or additional lightering as per seabed type assessment.

8. Upon successful refloat, secure vessel and monitor for residual ground reaction; if vessel drifts or settles again, deploy additional tugs or anchor barges to stabilize position; report final status to command center and update resource ledger for future deployment.
```
