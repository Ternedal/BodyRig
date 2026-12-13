# BodyRig Person Studio

BodyRig V1 har en lokal browser-UI til at bygge og vedligeholde **flere personer**. UI'et er den normale menneskelige workflow-flade; PowerShell-gates underneden forbliver authority for fysisk clone/release evidence.

## Start på Windows

Fra et clean BodyRig checkout, efter bootstrap af repoets `.venv`:

```powershell
.\start-windows.ps1
```

Launcheren:

- kræver `.venv\Scripts\python.exe` og `.venv\Scripts\bodyrig.exe` fra dette checkout,
- beviser at `.venv` importerer `bodyrig` fra netop `<checkout>\bodyrig\__init__.py`,
- kræver valid Git HEAD og clean checkout,
- starter kun BodyRig på loopback `127.0.0.1:8775`,
- gemmer lokal PID/root/revision launcher-state under `%LOCALAPPDATA%\BodyRig`,
- nægter at genbruge en service på port 8775, hvis den ikke kan bindes til denne launcher/checkouts state,
- åbner `http://127.0.0.1:8775/` i browseren.

Brug `-NoBrowser`, hvis servicen skal startes uden automatisk browseråbning.

## Mine personer

Venstre side er et bibliotek, ikke en singleton-profil. Hver person har stabilt `person_id` og sin egen historik for:

- body-kandidater,
- VoiceRig-kandidater,
- personality-kandidater,
- godkendte Person Revisions.

En kandidat ændrer aldrig den aktive person alene.

## Krop

**Byg ny body-kandidat** bruger personens Stash performer-binding og starter den samme canonical physical pipeline som CLI-flowet. UI'et må ikke omgå `clone-body-from-stash-ready.ps1` eller Gate A.

En færdig build bliver kun `body-rXXXX` kandidat. Den kan previewes og kommenteres.

Fri body-feedback bliver først oversat til synlige, strukturerede forslag. Ukendt feedback ændrer ingenting på et gæt.

Body-kandidatlisten har desuden **Vis kandidat**, som skifter den lokale inspektionsrevision uden at ændre aktiv Person Revision eller assembly-valg. Preview, review-status og VRM-download følger dermed den konkret inspicerede body-revision.

Body-previewet har også en read-only **Download VRM**-kontrol for den konkret viste `body-rXXXX`. Downloaden bruger den eksisterende revision-scopede `GET /api/v1/people/{person_id}/body/avatar`, som revaliderer package-bytes før `avatar.vrm` læses. Download ændrer ingen kandidat, aktiv Person Revision eller runtime-state.

## Stemme

Stemmefanen læser VoiceRigs lokale bibliotek over loopback. Brugeren vælger en konkret VoiceRig-stemme i stedet for at skrive voice-id eller filesystem-path manuelt.

Ved binding gemmer BodyRig:

```text
voice-rXXXX
  voice_id
  voice_package (.mrvoice filename)
  package_sha256
```

VoiceRig ejer fortsat selve `.mrvoice` og TTS-runtime.

Stemme-fanen har også en **Voice Test Bench**, hvor en gemt voice-revision kan syntetisere en vilkårlig testtekst via den eksisterende revision-scopede `POST /voice/synthesize`. Backend revaliderer den hash-bundne VoiceRig-package før WAV returneres. Test Bench gemmer eller aktiverer intet, rydder lokale Blob-URL'er ved nyt resultat/personskift og invaliderer straks et tidligere test-WAV ved ændret voice-kandidat eller testtekst. En in-flight synthese er bundet til person + revision + request-serial; et stale svar kasseres, hvis konteksten skifter under kaldet.

Gemte voice-kandidater kan afspilles direkte fra kandidatlisten via den eksisterende revision-scopede `GET /api/v1/people/{person_id}/voice/preview`. Endpointet revaliderer den hash-bundne VoiceRig-package før WAV-preview returneres. Afspilleren bruger `preload=none` og ændrer hverken kandidatvalg eller aktiv Person Revision.

## Personlighed

Personality-fanen opretter immutable `personality-rXXXX` kandidater med instructions, standardsprog, stilnoter og feedback.

Personality-teksten i BodyRig er **kilde-/versionsdata**, ikke i sig selv bevis på runtime-adfærd. Under samlet audition sender BodyRig den valgte personality som en midlertidig `system`-message til ModelRigs eksisterende `/api/v1/chat`. Det ændrer ikke ModelRigs globale/default personality-state.

ModelRig ejer execution. BodyRig ejer versionering, audition-evidence og den tværgående Person Revision-gate.


Personality-fanens sticky control strip er nu en ren structured-state consumer. `person_app.js` publicerer valgt `person_id`, kandidatantal og aktiv canonical personality-binding på `personalityControlStrip.dataset`, mens `personality_workspace.js` publicerer Guided/Audition mode, readiness, label og den Person-id som iframe-workspace faktisk er bundet til. Strippen accepterer kun versioneret state og kræver, at `labPersonId` matcher den aktuelt valgte Person, før Personality Lab kan være `ready`. Kandidat-DOM, `personalityWorkspaceStatus`-tekst og `Personlighed …`-pillens label bruges ikke længere som readiness authority. Ved personskift eller malformed/delvis state vises `Ukendt` fail-closed, indtil workspace-bindingen igen matcher den valgte Person.


Historik-fanens sticky control strip er tilsvarende fail-closed. `person_app.js` afleder en read-only summary direkte fra den valgte Person Profile: historikrevisioner skal have entydige revision-id'er, `active_person_revision` skal matche præcis én Person Revision, og den aktive Person Revision skal referere til præcis én eksisterende body-, voice- og personality-revision. Strippen læser kun denne eksplicitte data-state fra `historyList.dataset`; den tæller ikke placeholder-DOM og fortolker ikke labels som authority. Manglende/dublerede revisioner eller ufuldstændige bindings vises som ukendt/ugyldig readiness og bliver aldrig grønne.

Historik og Saml person kan nu åbne en read-only Person Revision evidence inspector fra hver godkendt revision. Inspector-endpointet revaliderer den eksakte assembly mod de aktuelle body/voice/personality bindings, verificerer audition receipt + WAV, genberegner audition-receiptets SHA-256 og verificerer assembly receipt v2 før `verified=true` vises. UI'et eksponerer kun bounded review-/runtime-/hashmetadata og den allerede verificerede audition-audio route; raw audition-prompt og raw ModelRig-reply eksponeres ikke. Legacy v1 receipts kan identificeres read-only, men markeres eksplicit som ikke audition-bundne og ikke reaktiverbare under den aktuelle policy. Inspector-komponenten har ingen POST-, activation-, review- eller execution-authority.


Drift-fanens Operations control strip er også fail-closed og navigation-only. `operator_control_plane.js` publicerer efter hver authoritative refresh et versioneret, struktureret DOM-snapshot på `operationsControlStrip.dataset`: service-health er kun `ready`, når alle canonicale services både er friske og blocker-frie; execution er kun `ready`, når jobs/launch-feeds er læsbare og ingen aktuelle job/launch-attention findes; Digital Twin er kun `ready`, når de strukturerede `digital_twin_ready=true` og `production_activation=true` booleans begge er til stede. Under refresh sættes hele snapshot'et eksplicit til `checking`. Strippen fortolker ikke summary-tekst, badges eller danske/engelske nøgleord som authority; manglende eller ukendt snapshot-version/state vises som `Ukendt`.


Body-fanen loader nu hele den eksisterende **High-fidelity Body-kæde**: source review-preview, component visual review, hair deformation review, hair promotion og continuation. Modulerne monteres i den rækkefølge, deres eksisterende canonical gates forventer. Body-fanen loader nu også den eksisterende **High-fidelity continuation**-flade. Den finder den persisted high-fidelity preview for den valgte body-revision, viser component/package/gate-status og kan kun starte den næste gate gennem den allerede eksisterende typed `/continuation-action` backend. Operator-input-gates forbliver eksplicitte; production vises kun som klar, når canonical continuation-status både rapporterer `production_ready=true` og `production_activation=true`. UI-wiringen introducerer ingen ny authority-kontrakt.

## Saml person

Dette er compatibility-gaten.

1. Vælg én body-, voice- og personality-kandidat.
2. Vælg en konkret ModelRig-model.
3. Skriv eller behold auditionens testprompt.
4. Klik **Kør samlet audition**.
5. BodyRig revaliderer `.mrbody`, downloader/re-hasher den konkrete `.mrvoice` og genberegner personality-bindingen.
6. BodyRig beregner et `assembly_fingerprint` for den eksakte body + voice + personality-kombination.
7. BodyRig verificerer unauthenticated ModelRig `/healthz` som `service=modelrig-server` med en gyldig `version`; først derefter må bearer-tokenet bruges mod protected ModelRig-routes.
8. BodyRig sender den valgte personality som `system` og audition-prompten som `user` til ModelRig uden at ændre global ModelRig-state.
9. Det faktiske ModelRig-svar vises i UI'et.
10. Umiddelbart før TTS verificerer BodyRig VoiceRig `/api/health` som `service=voicerig` med en gyldig `version`.
11. Det samme ModelRig-svar sendes til den hash-bundne VoiceRig-stemme og syntetiseres til WAV.
12. Body-previewet skal være loadet, personality-kilden og ModelRig-svaret skal være vist, og den syntetiserede WAV skal være afspillet til ende.
13. Først derefter åbnes compatibility-reviewet.
14. Bekræft:
   - krop ↔ stemme,
   - stemme ↔ personality/adfærd,
   - krop ↔ personality/adfærd,
   - samlet troværdighed.
15. Skriv review-note og godkend.

Skiftes body, voice, personality eller ModelRig-model efter audition, nulstilles audition og review. Ændres testprompten, nulstilles de også. Et tidligere ModelRig-svar må altså ikke genbruges til en anden kombination eller prompt.

### Deep-link fra Personality Audition Suite

En successful forseglet Personality Audition Suite kan åbne **Saml person** med exact `person_id`, `body-rXXXX`, `voice-rXXXX` og `personality-rXXXX` forvalgt via query-parametre. Person Studio validerer, at de tre revisions-ID'er tilhører den valgte Person, før de sættes.

ModelRig-modelnavnet fra suiten bæres også med. Person Studio venter på den live ModelRig-library og forvælger kun modellen, når det eksakte navn stadig findes. Et stale modelnavn giver tomt modelvalg + operator-advarsel; det må ikke falde tilbage til bibliotekets første model uden menneskelig beslutning.

Deep-linket genbruger **ikke** suite-audition som canonical Person audition. Ved handoff er assembly-state fortsat nulstillet, og **Kør samlet audition** skal køres igen. Review-felterne forbliver låst, indtil den normale body/ModelRig/VoiceRig execution- og afspilningsgate er opfyldt.

## Audition evidence

En fuldført samlet audition materialiseres create-only som `bodyrig-person-audition` v1. Evidence binder mindst:

- `person_id`,
- `assembly_fingerprint`,
- `modelrig_service = modelrig-server`,
- `modelrig_version` fra den health-validerede execution-runtime,
- valgt ModelRig-model,
- `voicerig_service = voicerig`,
- `voicerig_version` fra health-preflightet umiddelbart før synthesis,
- SHA-256 af audition-prompten,
- SHA-256 af det faktiske ModelRig-svar,
- SHA-256 af den VoiceRig-WAV, der blev afspillet.

Execution provenance er request-local og forbruges ved receipt-materialisering. Mangler ModelRig- eller VoiceRig-runtime provenance, bliver audition receipt ikke skrevet. Provenance fra en fejlet/forladt audition må ikke genbruges til en senere audition.

ModelRig bearer-token, Stash-token, URL-credentials og andre secrets indgår ikke i evidence.

Approval-requesten medbringer `audition_id`. Serveren revaliderer den valgte assembly og audition-evidence igen; en audition fra en anden assembly kan ikke bruges til approval.

## Person Revision

Et godkendt bundle bliver fx:

```text
person-r0007
  = body-r0003
  + voice-r0002
  + personality-r0005
```

BodyRig skriver samtidig en create-only `bodyrig-person-assembly-receipt` v2. Receiptet binder Person Revision til:

- det eksakte `assembly_fingerprint`,
- body/voice/personality bindings,
- `audition_id`,
- SHA-256 af det create-only audition-receipt, som operatøren faktisk reviewede.

Da audition-receiptets hash indgår i assembly-receipt v2, er ModelRig/VoiceRig runtime-versionerne transitivt bundet til den godkendte Person Revision.

Kun den samlede `person-r0007` kan blive aktiv.

En tidligere Person Revision kan kun genaktiveres efter revalidation af body-/voice-bytes, personality-fingerprint, audition receipt/WAV og assembly receipt. Hvis fx den auditionerede WAV eller runtime-provenance i receiptet ændres, fejler reaktivering.

Legacy assembly-receipt v1 kan fortsat læses som historik, men mangler den nye runtime-audition-binding og må derfor re-auditioneres før ny aktivering.

## Flere personer

Der kan ligge mange personer i biblioteket samtidig. En ny Anna-revision påvirker ikke Peter, Sara eller andre profiler.

Det fælles ModelRig-lag skal vælge en `person_id` og anvende personens aktive `person-rXXXX` atomisk. ModelRig må ikke skifte kun voice eller kun personality bag om Person Revision-kontrakten.

ModelRig har sit eget person-register (`modelrig-person-registry/v1`, ModelRig #752); forholdet til BodyRigs register er ikke defineret i dette repo (se `PERSON_PROFILE.md`, "Cross-product ownership").

## Local-only integration

Standardporte:

- BodyRig: `127.0.0.1:8775`
- VoiceRig: `127.0.0.1:8765`
- ModelRig: `127.0.0.1:8080`

BodyRig afviser som standard ikke-loopback requests. BodyRig→VoiceRig og BodyRig→ModelRig klienterne accepterer kun loopback-hosts.

ModelRig kræver bearer-token også på loopback. BodyRig læser det fra `MODELRIG_TOKEN`; standard-URL er `http://127.0.0.1:8080` og kan sættes via `MODELRIG_URL`, men stadig kun til loopback. Tokenet bruges kun til transport og må ikke ende i Person Profile, audition evidence eller assembly receipts.

Stash-token, ModelRig-token og andre secrets må ikke ende i Person Profile, evidence eller portable runtime-assets.

Drift har også en **Speech Timing Console** til kontrolleret test af den aktive runtime-utterance via `POST /api/v1/runtime/speech-timing`. UI'et lader ikke operatøren indtaste et frit utterance-id; det bindes til den canonicale `runtime.state.utterance_id`. State er begrænset til `start/update/stop`, elapsed til 0–3.600.000 ms, amplitude til 0–1 og viseme til backend-kontraktens bounded format.

Drift har desuden en **Runtime Cue Console** til eksplicit operator-test af den aktive body via den eksisterende `POST /api/v2/runtime/cue`. UI'et eksponerer hele den whitelistede BodyCue v2-semantic surface (standard-gaze eller valideret `object:<id>`, gesture, posture, emotion, energy/intensity, locomotion/effort og `duration_ms`), binder cue'et til den aktuelt aktive runtime-body og lader backend udføre den endelige strict Pydantic-validering. Panelet har ingen raw JSON-, review-, release- eller production-authority.

Drift viser den canonicale **Runtime Session** fra `GET /api/v1/runtime/state`: aktiv body, aktiv utterance, bounded cue-signaler, speech timing og snapshot-tidspunkt. Kortet er observationsflade og kan ikke sende BodyCue eller speech-timing. Den tidligere generiske `revision ?`-visning er fjernet, fordi `RuntimeState` ikke har et revision/generation-felt.

BodyRig Drift viser også et **Body Library** fra den eksisterende `GET /api/v1/bodies`-route. Kortet viser installerede `.mrbody`-pakker og markerer den body, som runtime aktuelt rapporterer som aktiv. En installeret, ikke-aktiv body kan vælges med **Aktivér runtime**; handlingen kræver eksplicit confirmation og bruger kun den eksisterende typed `POST /api/v1/bodies/{body_id}/activate`, som revaliderer `.mrbody`-pakken før BodyPrint aktiveres. Et body-skift er en runtime-session boundary og rydder aktiv utterance/speech timing. UI'et tilføjer fortsat ingen import/free-path authority.

## Control room navigation

Person Studio's global HUD, command palette and Live Activity drawer reuse already-rendered Person Studio/Drift state and do not introduce a second authority path.

The global HUD now consumes a versioned structured state snapshot published by the Overview cockpit instead of parsing rendered labels such as `6/6`, `Krop —` or revision pills. Person name/revision, pipeline counters and body/voice/personality binding states are explicit `personHud.dataset` fields derived from the authoritative Person Profile + Digital Twin read. Missing, malformed or unknown snapshot state fails closed in the HUD. Drift likewise publishes explicit active/unseen attention counts; the HUD no longer infers operator attention from badge text. The HUD remains presentation/navigation-only and performs no fetches or mutations itself.

Mission Control now follows the same authority boundary. The Overview cockpit publishes a versioned structured mission snapshot with explicit `attention` / `next` / `complete` / `unknown` kind, bounded detail, validated target tab and navigation label. Mission Control no longer scans rendered attention/next-action text, searches for the first clickable node, or infers a target from words such as `voice`, `photoreal`, `M6` or `audition`. Invalid or incomplete snapshots fail closed with a disabled action. Navigation remains presentation-only and uses only the existing Person Studio tabs.

Person Topology is structured on the same principle. Overview publishes source, body, voice, personality, canonical Person Revision and Digital Twin states explicitly on the topology card. The map no longer parses `Person —`, component pills, Stash labels or Digital Twin badge copy. Canonical revision inconsistency is represented explicitly as `invalid`, and Digital Twin only lights as ready from structured `digital_twin_ready=true` plus `production_activation=true`. Missing or malformed topology state fails closed as unknown.

Overview-fanens sticky control strip er nu også kun en structured-state consumer. `person_overview_cockpit.js` publicerer pipeline-completion, canonical Person Revision-binding, Digital Twin readiness og den allerede prioriterede next-action direkte på `overviewControlStrip.dataset`. Strippen parser ikke længere `Komplet`, `Ingen`, `M6 klar` eller den renderede attention/next-action DOM for at træffe readiness-beslutninger. Manglende eller ugyldig state vises som ukendt.

Body-fanens sticky control strip følger samme kontrakt. `person_app.js` publicerer valgt/latest body-preview state fra den aktuelle Person Profile, 4-view review-komponenten publicerer `checking` / `ready` / `missing` / `blocked` direkte fra package-bound review-valideringen, og release-status publicerer production, fidelity, human-review og canonical next-gate state direkte fra release-status payloaden. Strippen læser kun disse versionerede `bodyControlStrip.dataset` felter; den parser ikke badges som `4/4 hash-bundet`, `Review PASS`, `HF-komponenter komplette` eller `Production klar`. Manglende eller delvis state vises fail-closed som ukendt.

Voice-fanens sticky control strip bruger struktureret state. `person_app.js` publicerer VoiceRig-library load-resultat, det aktuelle select-valg, antal voice-kandidater og aktiv canonical voice-binding på `voiceControlStrip.dataset`. Strippen parser ikke `voiceLibraryStatus`, kandidat-DOM eller `Stemme …`-pillens tekst for at afgøre readiness. Library-fejl og initial loading repræsenteres eksplicit som `blocked`/`checking`, mens aktiv binding kun kommer fra den valgte Person Revisions bundle.

Saml person-fanens sticky control strip er state-båret. `person_app.js` publicerer antal valgte komponenter, assembly/audition lifecycle (`idle` / `running` / `ready`) og review-lock direkte fra den canonical `state.assembly` + `auditionReady()` logik. Strippen parser ikke fingerprint-, body-, voice-, personality- eller review-badges for at afgøre readiness.

The Drift monitor now keeps that rendered state fresh while Person Studio is visible even when the operator is working on Overview, Body, Voice, Personality or another tab. Visible background monitoring uses the same bounded GET/read paths as Drift itself at a slower cadence than the active Drift tab. A browser tab that is actually hidden performs no monitoring reads; it keeps a wake-up timer only and performs an immediate refresh when the page becomes visible again. Changing the selected Person also refreshes the monitor while the page is visible, so global attention cannot remain scoped to the previously selected Person.

When Drift has current operator-attention items, the HUD attention signal opens Live Activity first instead of forcing the operator directly into the full Drift tab. Live Activity now consumes versioned, bounded structured snapshots published by Drift on the already-rendered attention/job/launch/Photoreal nodes; it no longer clones source rows or parses rendered labels/detail text. Missing, overlong, control-character-bearing, unknown-kind or unknown-state snapshots fail closed and are omitted from the drawer. Attention active/unseen counts are likewise accepted only from the versioned structured attention badge, while the selected Person name comes from the versioned global HUD snapshot.

Attention navigation still proxies only the already-existing source navigation button, using the structured action label rather than button text. If the source item has been replaced by a refresh, the drawer refreshes instead of invoking a stale action. Persisted jobs and operator launches expose navigation-only **Åbn i Drift** drill-downs keyed by their structured activity kind/id. The drawer resolves the exact currently rendered Drift row before scrolling and never mirrors or exposes cancel, VoiceRig choice, operator execution, audio preview, expanded evidence/logs or any other mutation control. Photoreal Live Activity consumes only the bounded structured Photoreal title/state/detail snapshot; it never reads the visible badge or preformatted diagnostic text as authority.

Operator attention is delta-aware per canonical Person scope. The first authoritative/read-only monitor result for a Person with no retained browser-local attention state establishes a silent baseline. After that, only newly appearing semantic attention keys — for example a service changing to stale/offline, a job entering an operator-input state, a new Photoreal/Digital Twin gate, or a newly failed canonical launch — are marked as unseen. Person switches restore that Person's own retained active/unseen semantic-key set when it is still fresh; a previously unseen blocker that resolved while the Person was not selected is removed, while a genuinely new current key is marked new.

Unseen attention is highlighted in Drift, the global HUD and Live Activity until the operator opens Live Activity. Opening the drawer acknowledges the current unseen set but does not resolve, hide or mutate the underlying blockers; active attention remains listed until the authoritative/read-only state clears it. Acknowledgement and the last observed semantic-key set are stored browser-locally for up to 24 hours under canonical `person-<32 hex>` / `no-person` scopes, bounded to 64 scopes and validated attention-key prefixes. Persistence contains only active/unseen keys plus timestamps — never blocker text, actions, secrets, backend evidence or execution state. Storage failure degrades to session-only highlighting and never changes authority.

Multiple open Person Studio tabs now consume browser `storage` events for that same bounded attention payload. Cross-tab synchronization is deliberately one-way in authority terms: another tab may clear the local **unseen** marker only when it reports the same active semantic key as already seen; browser storage can never add a new unseen key, replace the current authoritative active-key set, trigger network reads or invoke an action. New blockers still originate only from each tab's own bounded Drift GET monitoring. This prevents an acknowledgement in one tab from leaving stale **NY** indicators in another tab without allowing localStorage to become monitoring authority.

The feature still uses no browser notifications, sound, auto-navigation or additional network/action authority.

The command palette is a true keyboard modal: opening it captures the previously focused element, focus is trapped inside the palette while it is open, Escape/backdrop close restore focus when the original element still exists, and the search input exposes combobox/listbox semantics with `aria-activedescendant` synchronized to the highlighted command. The command palette exposes **Kræver handling** only while the current Drift attention badge is non-zero. It routes to the same Live Activity surface. The palette now also consumes the same versioned structured HUD and Mission Control snapshots as the other global control-room layers: selected-person context comes from `personHud.dataset`, not the rendered person-name label, and **Næste handling** is present only when Mission Control reports a valid structured `attention` or `next` state with an allow-listed target tab. The palette revalidates that snapshot again when the command is executed, so a stale or malformed Mission target becomes a no-op instead of navigation authority. `unknown` and `complete` mission states expose no next-action command.


Drift now also includes a read-only **Motor State v3** monitor sourced from the canonical `GET /api/v3/runtime/motor-state` endpoint on the existing Drift refresh cadence. The card validates `type=bodyrig-motor-state`, `version=3`, bounded core motion values and bounded optional performed-state fields before rendering motion, expression, gesture, gaze, posture, locomotion and speech. Invalid or unavailable state fails closed as unknown. Raw `embodiment.observed` evidence is deliberately not rendered or treated as a second personalization/runtime authority, and the monitor exposes no cue/action endpoint.

None of these control-room layers performs fetches, POSTs, shell execution, review approval or activation; the underlying typed Person Studio/Drift controls remain the only action authority.


## Visuelt udtryk

Person Studio bruger Kalivs farveroller. Kilden er ModelRigs
`assets/design/kaliv-ui-guide/kaliv-ui-tokens.json`; BodyRig har værdierne i
`:root` i `bodyrig/ui/styles.css`.

- **Ember** (guld: `--ember`, `--ember-fill`, `--on-ember`) står for identitet,
  body authority og vedvarende tilstand. `--accent` peger på Ember.
- **Signal** (blå: `--signal*`) står for live tracking, inferens og
  runtime-aktivitet, og for den aktuelle form i personlighedsmatricen. Signal findes
  ikke i Kalivs tokenfil; rollen er BodyRigs egen.
- Tilstande har deres egen rolle og låner ikke accentens farve: aktiv/valgt er Ember,
  godkendt (`verified`, `pass`, `saved`) er `--ok`, forældet eller undervejs
  (`legacy`, `saving`) er Kalivs `warn` (`#A08050`), og "kræver handling", `blocked`
  og `invalid` er `--danger` — i topologien som i HUD og Mission Control.
- HUD'ens opmærksomhedssignal har to tilstande, der skal kunne skelnes uden
  bevægelse: drift, der er set (`.attention.active`), har tekst i `--danger` og en
  svag kant; drift, der ikke er set (`.attention.has-new`), har tekst i `--text`,
  stærkere kant og glød. Pulsen på prikken kommer oveni, og kun hvor
  `prefers-reduced-motion` tillader det. Teksten selv siger også forskellen
  ("· NY 2"), så tilstanden hænger ikke på farve alene; testen holder også det.
  Tekstfarven for ny drift er den samme som for et almindeligt aktivt signal; de to
  skilles af teksten, af gløden og af kantens og prikkens farve (`--danger` mod guld).
- Gemmetilstanden i personlighedsmatricen har fire tilstande, og teksten har samme
  rolle som prikken: ikke gemt arver tekstfarven, klar er Signal
  (`--signal-light`), gemmer er `warn`, gemt er `--ok`.
- `person_studio_futuristic.css` er control room-laget: gradienter, glas og glød.
  Det indlæses sidst og må ikke gendeklarere farverollerne. Det gjorde det indtil
  december 2026 (teal på `:root`), så Person Studio afveg fra resten af Kaliv, mens
  testen af `styles.css` var grøn.

`tests/test_ui_brand_identity.py` holder kontrakten:

- Hver rolle deklareres præcis én gang, på `:root` i `styles.css`, med den rigtige
  værdi. Det gælder på tværs af alle stylesheets, `<style>`-elementer og
  `style`-attributter, så en senere deklaration ikke kan vinde kaskaden.
- Scripts når kun præsentationen gennem en lukket liste. En tilstands farve hører til
  en klasse i et stylesheet, så et script må røre `element.style.<egenskab>` for de
  få layout-egenskaber, der står i `SCRIPT_STYLE_PROPERTIES`, og intet andet. Det
  betyder blandt andet: ikke `.style[...]`, ikke style-objektet i en variabel eller
  taget ud med `const {style} = …`, ikke `setProperty` eller `cssText`, ikke
  attributnavne som `fill` og `style` som streng eller nøgle (uanset store og små
  bogstaver), ikke stylesheets eller scripts indlæst fra script, ikke tegning på et
  canvas, og ikke de gamle farveegenskaber på `<body>`. Et script nævner slet ikke
  ordet farve (`color`/`colour`). Det gælder `.js`-filer, `<script>`-elementer,
  `on*`-attributter og `javascript:`-adresser. Markup, et script bygger, læses som
  CSS, så dens `style`- og farveattributter skal være fast tekst.
- Det ene `<style>`-element, et script opretter (`personality_workspace.js`, til den
  indlejrede ramme), læses som CSS og holdes som resten.
- Sider læses to gange: af en HTML-parser, der ved, hvad et tag og en attribut er
  (et `>` i en citeret værdi, store bogstaver, `&#x6d;` for et m), og som tekst. Det,
  en af læserne finder, holdes mod kontrakten. Deler de to en side forskelligt, bliver
  siden afvist.
- CSS læses med strenge og `url(…)` holdt hele, så en regel ikke kan gemmes mellem to
  strenge med `/*` og `*/`. En backslash uden for en streng afvises, fordi den kan
  stave et hvilket som helst navn (`\6d agenta` er `magenta`). En regel, der har
  indlejrede regler, får også sine egne deklarationer læst (`.a { color: …; & span { … } }`).
  Kun det, CSS selv regner for whitespace, tæller som whitespace; et hårdt mellemrum
  (U+00A0) uden for en streng afvises, fordi en browser læser det som en del af navnet.
- Sider indlæser kun stylesheets og scripts, der er filer i `bodyrig/ui`. Det, der
  hentes andre steder fra, bliver ikke læst af kontrakten.
- Hvad testen ikke kan se: et navn, der først sættes sammen, når scriptet kører
  (`element["st" + "yle"]`, en streng-escape, et navn fra data), eller kode, der hentes
  og køres under kørslen. Kontrakten skal stoppe en ny palet,
  der kommer af vane, ikke en, der er sat ind med vilje. Læseren er testens egen og
  ikke en browsers: den er fælles for BodyRig og VoiceRig, og en skrivemåde, den læser
  forkert, rettes dér, ét sted.
- Hver farve i `bodyrig/ui` er en Kaliv-rolle, en Signal-rolle eller sort/hvid (skygger
  og overlays), skrevet som hex eller `rgb()`/`rgba()`. Farvenavne, `hsl()`, `oklch()`,
  `color()`, `color-mix()` og lignende afvises, fordi de ikke kan holdes op mod en liste.
  Der er ingen undtagelser; en ny farve kræver en ny rolle.
