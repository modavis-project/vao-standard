# VAO fixtures

Fixture files in this repository are CC BY 4.0 unless a nested notice says otherwise. Their conformance values may be synthetic or may describe separately held development inputs; referenced external assets retain their own rights and are not relicensed here. Fixtures validate data-exchange and processing semantics only and are not scientific evidence, benchmark truth, or certification of a real instrument.

`MMIC/1.0.0` supplies the VAO 0.6.0 mechanical-music fixture set: 16 original synthetic examples, each with complete and bootstrap carriers, JSON/RDF/JSON-LD projections and deterministic source assets. These MMIC data are CC0-1.0; embedded reference code and dependency locks retain Apache-2.0. The [MMIC fixture guide](MMIC/README.md) describes coverage and limitations.

`VAO06/workspaces/koto` is a VAO 0.6.0 core example of a plucked string instrument with movable bridges: 13 strings, 13 bridges and a body coupled in both directions, two tunings, one pressed string, two deterministic traces and computed body resonances. It describes a computer model, not an existing koto; its data files label every input as published, computed, fitted or assumed.

`VAO05` retains the 0.5 regression fixtures, including identified-carrier descriptor/release contracts. `VAO04` retains the finalized 0.4 regression set. Their versioned bytes remain unchanged.

- `VAO04/descriptors/kinoorgel-multimodal-scientific.example.json`: complex valid 0.4.0 manifest covering scientific, multimodal, physical, playable, and runtime semantics.
- `VAO04/descriptors/cuntz-positiv-acoustic.example.json`: complex positive spatial/acoustic integration fixture; its values demonstrate conformance structure, not independently certified acoustic results.
- `VAO04/companions`: positive release, pack, receipt, and explicitly legacy Zenodo projection contracts. The release, pack, and `materialization-receipt-minimal` examples cross-check against the exact minimal manifest/carrier; `materialization-receipt.example.json` independently exercises verified and blocked acquisition states with clearly synthetic identities.
- `VAO04/workspaces/minimal`: small valid unpacked carrier migrated from the private 0.3 fixture with one exact text realization.
- `VAO04/carriers/minimal.vao`: deterministic packed form of the minimal workspace.
- `VAO03/valid/embedded-private`: private-draft source retained only to test migration.

The packed carrier is regenerated from its workspace by the release checks and must remain byte-identical.
