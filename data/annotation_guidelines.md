# Classification Codebook: Thing Interaction Failures (TIFs) in Home Assistant

## Objective
This document defines the criteria used to classify Home Assistant issues and pull requests (PRs) as either containing or not containing a Thing Interaction Failure (TIF).

## Definition of a TIF in Home Assistant
A Thing Interaction Failure (TIF) occurs when two or more resources—such as hardware devices, software integrations, network protocols, cloud services, or concurrent control logic—enter a state of conflict, concurrency, or desynchronization that results in a failure, unexpected behavior, or system crash. **The failure originates from the interaction among resources rather than from an individual resource itself.**

---

## Inclusion Criteria (Minimum Requirements)

To be classified as **YES (TIF)**, an issue **must satisfy all three** of the following criteria:

1. **Multiple Resources:** The failure must explicitly involve at least two distinct components or states operating within the same ecosystem (e.g., Wi-Fi vs. Ethernet; a Zigbee integration conflicting with a Wi-Fi integration; Sensor A and Sensor B triggering conflicting actions simultaneously).

2. **Interaction Dependency:** The problem only occurs because of the presence, state, or concurrent execution of another resource.

3. **Isolation Test:** It is clear from the issue description—or can be inferred with high confidence—that if the involved resources were executed or tested independently, the failure would not occur.

### Typical Examples of TIFs

- Race conditions between two automations attempting to change the state of the same smart light simultaneously.
- Conflicts between network interfaces or communication channels (e.g., a TV repeatedly reconnecting because both Wi-Fi and Ethernet are active at the same time).
- API rate-limit violations caused by multiple Home Assistant integrations polling the same cloud service concurrently.

---

## Exclusion Criteria

If an issue matches **any** of the following conditions, it must be classified as **NO (Not a TIF)**, even if it contains interaction-related keywords.

1. **Isolated Functional Bug or Regression:** A single integration or component stops working after a Home Assistant Core update or device firmware update (e.g., an LG TV API changes and the power-on command no longer works).

2. **Automation as the Victim (Cascading Effect):** An automation behaves incorrectly because an isolated sensor failure produces incorrect input data. The automation itself is functioning as designed given the erroneous input.

3. **Frontend or User Interface (UI) Issues:** Problems involving Lovelace dashboards, buttons, CSS rendering, or the mobile application that do not affect backend control logic (e.g., a dropdown menu that fails to open).

4. **User Misconfiguration:** Incorrect YAML syntax, invalid IP addresses, missing permissions, or other configuration mistakes introduced by the user.

5. **External Infrastructure Failure:** Cloud service outages (e.g., Tuya or Sonoff), Internet connectivity problems, or physical hardware failures unrelated to interactions between resources.

---

## Special Rules for Borderline Cases

### Multiple Devices Without Interaction

If a user reports that multiple devices have failed (e.g., *"My LG TV stopped working and my Philips Hue lights are also unavailable"*), but there is no evidence of interaction or causal dependency between them, the issue should be classified as **NO (Not a TIF)**.

### Insufficient Information

### Insufficient Information

If an issue contains too little information to determine whether an interaction failure occurred (e.g., *"My Zigbee network is flapping"*), with no logs or contextual details, it should be classified as **NO (Not a TIF)**. This conservative criterion avoids introducing uncertain positive examples into the manually annotated dataset.