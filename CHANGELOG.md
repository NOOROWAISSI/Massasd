# V48 — Arabic testing and integrated mixing

Three primary navigation entries: AI Chef, Flavor DNA, Spice Atlas. My Blend opens as an embedded modal within the Atlas, retaining existing mixing controls and saved blends. Arabic is a testing locale with RTL, catalog names, main UI translations and Arabic prompts for local Gemma. Some older reference explanations, dynamic messages and structured chef cards remain English; Arabic chat currently uses the general validated model-response path. Browser and real Ollama testing are still required.

# MASSAD AI Studio V16

Run START-MASAD.bat after closing the previous server. Open http://127.0.0.1:8770/?view=chef. Same origin preserves local browser storage.

Recipe Generator, Spice Advisor, Spice Explorer, Live Cooking and Cooking Rescue no longer have separate navigation entries. Their old routes open the shared chef with an editable prompt. Recipe from ingredients opens an optional ingredient builder inside the chef. It sends ingredients, time, difficulty and missing-ingredient preferences to the same conversation, with shared servings, spice, diet and flavor profile. Filters are AI instructions, not verified constraints. The old separate local recipe search is not exposed. Cook with Me remains available in recipe cards. Other screens remain for review, including Spice Pairing.

Node syntax checks and two existing mocked backend tests passed; browser and real Ollama behavior not verified. No QR, commerce or product pages added.

V16 updates only Flavor DNA: bilingual questionnaire, portrait, taste map, traits, recommendations, blend and feedback. Stored answers retain canonical English values. Unanswered traits are unscored on new tests and omitted from the radar. Existing scores remain unchanged until retaking the test. The active family profile is shared with the chef. Suggestions are illustrative and rule-based; recipe buttons open the shared chef with an editable prompt. The rest of the studio remains unchanged (global navigation is English). Same port 8770.

## V17 — immersive Flavor DNA
Launch START-MASAD.bat after stopping the previous server (same port 8770). Opens Flavor DNA. Data-driven layered SVG sculpture, editorial layout, English/Dutch question-by-question quiz, existing profile/recommendation/chef actions preserved. Images are illustrative. This is an implemented approximation of the approved visual concept, not a pixel-perfect rendering or true 3D model. Node syntax and existing mocked backend tests pass; browser visual verification and real Ollama testing remain pending.

## V18 — viewport-first Flavor DNA
- Compact three-column portrait; side dialogs for quiz, blend, feedback, history and profiles.
- Removes repeated chef banner on Flavor DNA; uses existing navigation and direct chef actions.
- Preserves existing local storage, port 8770, and bilingual DNA controls.
- Desktop fit is intended for typical laptop viewports; small screens use responsive scrolling. Browser navigation was blocked in the test environment, so visual fit and dialog interaction remain unverified.

## V19 Flavor Lab
Interactive illustrated 3D-style jars (CSS, not WebGL), drag/drop and click to add, quarter teaspoon adjustments, undo/redo, animated mixing, EN/NL, saved blends and chef handoff. Catalog names reused from chef-catalog.json; no verified formulas or actual packaging. Existing V18 features retained.

## V21 Flavor Lab assistant
- Adds a rule-based Spice Buddy character that evaluates the current blend in EN/NL.
- Gives practical feedback: quantity too high/low, dominant spice warnings, unusual spice/base matches, and DNA heat mismatch.
- Suggests best use for the blend (e.g. roast chicken, maqluba, vegetables) and provides quick-fix buttons to add/reduce/remove spices.
- Keeps the animated bowl, drag/drop jars, saved blends and chef handoff.
- Suggestions remain illustrative and rule-based, grounded on the MASSAD catalog names already used in the project.

## V22 — in-scene Spice Buddy
Animated CSS jar moves and gestures in the mixing area; bilingual live speech bubble and quick fixes, with full advice in a side panel. Existing rule-based recommendations are retained, not verified culinary formulations. Not a true 3D rig or audio voice. Browser visuals not verified.

## V23 — contextual Spice Buddy
New local Ollama endpoint `/api/blend-analysis` generates bilingual advice from the current base, quantities, catalog, taste profile and latest addition. Automatic debounced requests, stale-state protection, cached results and instant offline pairing tips. AI-generated actions are constrained to catalog IDs and bounded quantities; advice is not a verified formulation. No paid API required. Browser and real Ollama output not tested here.

## V24 — Flavor Lab layout
Viewport-aware desktop layout, compact blend preview and separate action rows, full advice in existing drawer, horizontally scrollable selected ingredients, and responsive fallback for smaller windows. V23 AI logic retained. Syntax checked; browser screenshot attempt timed out, so visual fit is not confirmed.

## V25 — consolidated spice pairing
Standalone Spice Pairing removed from Studio navigation. Old pairing route opens Flavor Lab. Pairings button in Spice Library opens a side panel with catalog selection, reference pairings, optional local AI analysis and direct additions to the current bowl. Exploration does not alter the bowl until an add button is pressed. EN/NL supported. Browser and live Ollama not verified.

## V26 — unified studio
Three primary routes: AI Chef, Flavor DNA, Flavor Lab. Legacy routes redirect to their respective integrated experience. AI Chef contains a local kitchen drawer for catalog inventory, saved answers, saved lab blends, family recipes and culinary discovery. Explicit EN/NL inventory phrases can save or remove recognized catalog spices after confirmation; other questions go to the chef. Taste Detective is replaced by an AI-powered description-to-blend drawer in Flavor Lab, with explicit confirmation before replacing an existing bowl. No image recognition. Shared palette based on Flavor DNA (cream, olive, warm gold) with dark mixing stage retained. Existing local storage and port 8770 are preserved. Legacy passport stamps remain stored but are not displayed in the new drawer; family recipe editing/export/audio are not migrated. JS syntax and mocked backend tests passed; visual fit and real Ollama outputs not verified.

## V27 — spice-focused multimedia chef
Composer overflow CSS corrected; microphone dictation uses browser speech recognition (EN/NL), editable before sending. Read-aloud uses device speech synthesis. Voice cooking reads the actual parsed recipe ingredients one by one, waits for confirmation, then walks through steps. Repeat/pause/listen/manual next available; other questions can be sent to Ollama without advancing. Video links open language-specific YouTube searches, not verified individual videos. No YouTube API key required. Speech recognition may use browser vendor services and need internet; microphone permission and supported voices required. AI recipe prompt emphasizes spice quantities, timing, purpose and catalog limits. No guaranteed visual step images, curated video library or full natural voice timer commands in this version. Browser and real microphone/Ollama testing pending.

## V28 — updated product database
72 variants from the supplied Arabic list, including separate whole/ground anise, fennel and coriander. English/Dutch names and classifications are working translations, not verified commercial label text. 63 entries enabled in chef/kitchen; 55 enabled in teaspoon-based mixing lab. Unconfirmed or nonculinary items remain in the full JSON catalog but are excluded from culinary recommendations. Whole items and non-spice foods excluded from lab mixing. Existing IDs retained where reasonably compatible; old saved blends with discontinued IDs omit those items when loaded. No verified ingredients/allergens. Marketing images supplied in Photo.pdf are available via Spice inspiration in the chef; jar styling uses green/gold labels and dark lids inspired by those visuals (illustrative, not exact packaging). Existing local Ollama and voice features retained. JS syntax, catalog validation and two mocked HTTP tests passed; real Ollama, browser visuals and microphone not tested. Increased Ollama context to 8192 for larger catalog; may increase memory use.

## V29
- Scoped chef composer and independent desktop grid layout; mobile keeps normal page scrolling.
- Use my DNA now requests a personalized blend from Ollama, with preview, validation and explicit apply; no canned replacement on failure.
- All chef requests go through Ollama (including formerly hardcoded reference recipes); named DNA traits, questionnaire and saved blends passed in context. Existing cabinet commands remain local.
- Catalog IDs and generated blend quantities validated on server; culinary suggestions are estimates, not certified formulations.
- Syntax and mocked API tests run; actual Ollama and browser microphone require local verification.

## V30 — grounded local chef
- Keeps the existing free Ollama model qwen2.5:7b by default; MASAD_MODEL can select another installed model. No paid API.
- Discovery requests use JSON meal suggestions with validated fields and distinct titles, falling back to the existing text format. Numbered OPTION lines are normalized.
- All AI chat answers are buffered, checked for language, certain unsafe washing/temperature instructions and fabricated video links, then repaired once if needed. These are limited checks, not general culinary validation. Streaming text is disabled in this version to avoid displaying unchecked advice.
- Adds a bilingual editorial chicken Maqluba reference for compatible requests with deterministic serving scaling and a mild/no-cardamom adjustment. Reference recipe is explicitly labeled, not generated or manufacturer-certified. Other recipes use the local model. Not all variations or dietary constraints are covered.
- Adds general spice flavor knowledge for the blend engine and conservative caps for powerful spices. All product formulas remain unknown.
- Existing cooking video searches, voice functions, catalog, DNA and Lab remain. Language detection is heuristic; the answer language can follow the question. Full UI localization may require selecting EN/NL manually.
- Seven unit/integration tests passed with mocked AI where applicable. All JS passed Node syntax check. No real Ollama or browser visual test performed; other model-generated recipes can still contain errors. Use label instructions and review outputs.

## V31 — intent-specific spice advisor
- Explicit intent routing separates spice advice, comparisons, compatibility, recipes, discovery, substitution and rescue. Other intents still use the general local generation pipeline.
- Spice advice uses local model JSON generation and a separate review pass. Catalog IDs, quantities, duplicate families, premix alternatives and selected language are checked before rendering. Unknown premix compositions remain unverified. This is a limited validator, not a culinary guarantee.
- The Maqluba reference now displays practical teaspoon fractions. UI language no longer changes automatically in response to a question in a different language; conversation history is retained when toggling the Chef language. Video and recipe follow-up controls use tighter recipe detection. Ingredient labels use separate flex rows.
- Run `START-MASAD.bat` with the existing qwen2.5:7b model. To compare another locally installed Ollama model, close the old server, run `START-CUSTOM-MODEL.bat` and enter the exact installed model name; optionally enter a separate reviewer model. No paid API. Using two passes may increase latency. No model is automatically downloaded.
- Verification: `python -m unittest discover -v` (12 tests, mocked Ollama); `node --check` on all JS files; Python compilation. Real model outputs and browser layout remain untested in this environment. Model comparisons have not been performed.

## V32 — AI blend cards
Dedicated blend intent for requested spice mixes, validated catalog IDs, pantry matching for recognized explicit EN/NL product names, distinct normalized proportions, local generation and review. Cards show scaled quantities and transfer normalized teaspoons/kg to Flavor Lab or save a blend. Existing bowl replacement requires confirmation. Unsupported lab weights prompt conversion to 1 kg. Dutch common flavor terms localized; unsafe tasting wording rejected in spice advice. Run `python -m unittest discover -v` for 15 automated tests. Live Ollama and visual browser testing remain outstanding; pantry detection is lexical, not a complete natural-language constraint parser.

## V33 — local Gemma default and Lab reliability
- START-MASAD defaults to installed gemma3:4b; custom launcher remains available.
- Shared Ollama transport uses 4096 context by default (override MASAD_CONTEXT); Qwen 3/3.5 thinking disabled for API calls. Smaller context can reduce memory but may truncate long prompts.
- Lab analysis retries malformed/invalid model output once, reports validation vs transport errors, and Mix Blend retries a failed analysis. Console logs include error details. Offline advice stays explicitly labeled.
- Blend cards require at least two spices, reject repeated spice measurements in timing text, report validation feedback to the reviewer, and display fractional teaspoons. Common Dutch terminology normalized; not a full grammar checker.
- 20 automated tests with simulated model outputs, not live Ollama or browser verification.

## V34
Blend analysis now uses an explicit Ollama JSON schema and logs missing fields. Static assets are versioned and served without caching. Regression tests use mocked Ollama responses; real Gemma/browser testing remains necessary.

## V35
- Gemma 3 4B and V34 structured analysis schema retained.
- Ordinary lab edits show immediate local tips; Mix Blend triggers AI analysis. Identical completed analyses use the existing cache.
- Light amounts of selected mild individual spices are flagged in the server response; this is a conservative taste heuristic, not a tested formula. Pairing and personalization modes are excluded.
- Search clear button, visible filtered/total catalog count, and pagination clamping. Full mixable catalog contains 55 entries; a 1/1 filtered result is not evidence of catalog loss.
- Minor Dutch wording corrections. Automated tests use simulated model responses; live Ollama and browser tests remain unverified.

## V36 — living parchment frontend
- Shared parchment texture and spice/herb edge artwork across the three primary experiences, with warm translucent panels, olive controls, improved shadows and responsive decorative margins.
- Artwork uses only the decorative margins of the approved visual concept; UI remains real HTML, not a screenshot. Existing quiz drawer, chat, mixing stage, catalog, and AI functionality are retained.
- No new model, API, or dependency. Gemma 3 4B remains the default.

## V38 — offline photographic lab
New illustrative glass jar assets and live labels, textured ceramic bowl, projected Canvas spice particles and animated pouring/mixing. Uses no external libraries or paid services; this is a 2.5D renderer, not Three.js/WebGL or a physical simulation. Existing Gemma integration and controls retained. Visual assets are illustrative, not verified product packaging. Browser and real AI testing pending.

## V39 — MASSAD brand mark
Adds the Arabic MASSAD mark extracted from the supplied packaging image to the interactive jar labels, including the blend preview and pouring jar. Retains V38 jar geometry, live localized names and existing functionality. No change to AI or catalog.

## V40
Uses the supplied front package artwork, black cap and live product names in Arabic, English and Dutch; visible fill colors are illustrative. No changes to AI logic. Browser appearance not verified.

## V41
Filled packaging illustration textures with per-product estimated colors and grain; single live EN/NL name on green label. Arabic brand mark retained. Colors are illustrative, especially for blends with unknown composition. Browser appearance not verified.

## V42 — filled packaging and shelf presentation
Uses the supplied filled cumin packaging photo as the common jar reference, with estimated spice-specific recoloring of visible contents, a single live EN/NL name panel, and warm shelf styling. No AI changes. Product textures are illustrative, not exact product photography for every variety.

## V43 — readability and drawers
Full localized names under library jars; smaller proportional on-package labels. Lab drawers have a visible close header, outside-click and focused Escape dismissal. Taste history uses the drawer space without a nested 150px scrollbar. Dutch DNA dish labels localized.

## V44 — Spice Atlas / Flavor Mentor
- Click a jar to open an editorial product discovery dialog; use the separate + button or drag/drop to add. All 55 mixable catalog variants open this view. English and Dutch. Individual-spice family reference profiles, ingredient-use guidance, reference pairings, current-bowl comparison and searchable all-spice comparisons.
- Pairing percentages are explicitly editorial estimates on a small curated scale, not laboratory measurements or predictions. Unknown pairs, duplicate families and premixes without verified compositions are left unscored. Optional Gemma review uses the current bowl, food target, selected spice and optional comparison partner; it does not alter the bowl unless the user adds an ingredient.
- Replaced the visible animated mascot with a restrained editorial Flavor Mentor panel while retaining the analysis engine and mixing visuals. Full names remain below jars. Native modal supports close and Escape.
- Existing local setup unchanged. Run START-MASAD.bat. 25 Python tests (mocked AI) and five JavaScript pairing assertions; syntax checks. Browser navigation was blocked in the test environment, so visual and live-model end-to-end verification remain pending. Reference profiles are general culinary guidance, not certified MASSAD specifications.

## V45 — Spice Atlas
Open the Spice Atlas navigation entry or click any jar in Flavor Lab. The full-screen interactive atlas includes the existing 55 mixable products, searchable and paginated library, localized product cards, 45 editorial family-pair rules, shared dish matches, 14 dish contexts, flavor profiles for individual spices, and an estimated before/after flavor preview. Selecting a dish changes the AI analysis context without changing the underlying lab base or bowl. The explicit Add button adds 0.25 tsp/kg to the bowl. EN/NL switching updates the shared language preference. All AI requests use the existing local Ollama endpoint. Unknown premix compositions are not scored; flavor and pair percentages are editorial estimates, not measurements. Dish images are illustrative, including crops of the design reference. No external services or dependencies added. The three original screens remain intact. Tests: 25 Python tests, 16 Atlas JS assertions. Real Ollama and final browser rendering require local confirmation.

## V46 — Atlas visual refinement
Independent enlarged localized jar artwork, illustrative specimen graphics, translucent parchment panels, and mixing workspace retained as My blend.

## V47 — Atlas layout correction
Intrinsic grid rows, bounded product art and library tiles, responsive layout and a horizontally scrollable dish strip. Existing features and model unchanged.


## V49 — Chef workspace polish
Compact single-row composer, responsive chat-first sizing, parchment cards and condensed controls. Existing AI and localization behavior retained.

## V50 — local culinary intelligence
- V49 visual design retained. All three languages route recipe requests to the new culinary engine.
- Six multilingual editorial recipes in `culinary-v50.json`; alias-based local retrieval, not a vector database. References are starting points, not lab-tested recipes or a comprehensive world cuisine database.
- Ordinary matching reference requests render measured ingredients and steps locally. Customized or uncovered recipes use local Gemma JSON generation, separate review (same model by default), structural validation and one repair attempt. Invalid recipes are not shown. Existing catalog and spice profiles ground prompts; manufacturer blend formulas are unknown.
- `python -m unittest discover -q` includes the Arabic maqluba API regression, serving scaling, invalid ingredient rejection and simulated reviewer recovery. Live Ollama generation and browser behavior are not verified here. Non-recipe AI responses retain prior safeguards; this is not a complete culinary correctness guarantee.

## V51 — Live Voice Cooking
- A persistent hands-free, turn-taking dialogue replaces the previous step-reader voice mode. Start directly from the composer or a recipe, ask any cooking question, get spoken replies and automatically resume listening. Includes session transcript, pause/resume, manual interrupt, end call, typed fallback, spoken repeat/end commands and EN/NL/AR.
- Dedicated `/api/live-voice` passes recent conversational turns, available recipe and relevant V50 editorial reference to local Ollama, with limited language/safety checks and a repair pass when needed. Cooking context is bounded; no guarantee of perfect long-session recall or recipe accuracy.
- Microphone is disabled while the assistant speaks to prevent self-capture. Interrupt by pressing the interrupt button; this is not simultaneous full-duplex audio or automatic barge-in.
- Uses existing browser SpeechRecognition and speechSynthesis. No paid API, but speech recognition may use browser vendor online services; offline speech is not guaranteed. Arabic/Dutch voices depend on installed/browser voices. Chrome or Edge on localhost recommended, microphone permission required. No Whisper model installed or downloaded by this release.
- Automated Python tests cover context, repair and validation; real mic, speech playback, latency and live Gemma/browser behavior require device testing.

## V52 — Smart Culinary Memory & load protection (latest)

Start `START-MASAD.bat` after stopping the earlier server. No new Python packages are required. The default model is still Gemma 3 4B. The three studio screens and V51 voice conversation are preserved.

- Shared SQLite cache at `%USERPROFILE%\.massad-ai\culinary-cache.sqlite3` on Windows (outside the public web root); environment override `MASAD_CACHE_PATH` must also be outside the project. It survives restarts, stores hashed request keys and validated reusable answers, and uses WAL, bounded retention (2,000 answers, 30-day TTL), and a code/model/catalog/knowledge fingerprint. A model name change or changed rules invalidates prior entries; changing the weights of a model under the same tag is not automatically detected. New cache starts empty. Deleting the SQLite file and any WAL/SHM sidecars while the server is stopped clears shared memory. The cache is not a training dataset or a replacement for verified culinary facts.
- Generic, single-turn recipe requests in Arabic, Dutch and English: conservative dish/phrase matching; aliases for the same reference, serving count and locale are included in the key. Existing six editorial recipes are rendered locally; new eligible recipes are cached only after the existing structured generation/review/validation path succeeds. The generic allowlist includes common dishes, not every world dish. Customized or unknown wording outside the allowlist bypasses shared memory. Locale/servings differences are separate keys (reference recipes can scale without a model). Structured generic spice advice, generic English/Dutch chat blend suggestions and matching nonpersonal blend/atlas/pairing analyses are also cacheable; no blind similarity matching or free-text/private prompt caching.
- Personal dietary needs, taste profile, cabinet, saved blends, free-text blend descriptions, follow-up conversation and live voice are excluded from the shared persistent cache. This avoids recycling personalized responses across users. A user can start a new chat for an independent public question. The existing local browser history and saved items are unchanged.
- Single-flight per eligible request: concurrent identical misses share one validated result rather than calling the model ten times. Failures are not stored. SQLite failure is fail-open: valid answers may still be generated; persistence status/error count are visible.
- Default one active model pipeline (including review), up to four distinct model requests waiting; waits limited to 20 seconds, per-request pipeline deadline 240 seconds checked between model calls, per-call timeout up to 180 seconds. Overload returns HTTP 503 with Retry-After rather than an unbounded queue. A cached response does not acquire a model slot. A separate cap of 24 POST requests and 40 HTTP workers protects the local server. Socket read/write timeouts and bounded request size remain. Versioned assets use browser caching; HTML/API responses remain no-store. A cancelled browser request or timed-out upstream call may still finish on the model side, depending on Ollama; the app does not guarantee upstream cancellation.
- Configurable `MASAD_MODEL_WORKERS` (1–2, default 1), `MASAD_MODEL_QUEUE` (0–12, default 4), `MASAD_KEEP_ALIVE` (default 10m). The launcher sets `OLLAMA_NUM_PARALLEL=1`, `OLLAMA_MAX_QUEUE=8` if starting a new Ollama process; an already running Ollama service keeps its own settings. Raising model workers requires measuring RAM/VRAM; don't raise it blindly on a laptop.
- For testing, `GET http://127.0.0.1:8770/api/cache-status` returns aggregate cache hits/misses/coalesced/bypassed/entries and model load counts. Chat responses expose `cache` (hit/miss/coalesced/private-bypass when applicable); cache hits/coalesced responses get a small memory indicator in the chat. Clear the chat and repeat a generic question with no personalization to test reuse. Generic advice now uses the structured reviewer in Arabic too. Cache keys are distinct per locale, constraints and model configuration.
- Single-process localhost prototype, not an internet-facing production server. A public multi-instance rollout needs authentication, TLS/reverse proxy, per-client rate limits, a shared cache/coordination service, capacity planning and real concurrent inference benchmarking. No claim that a single laptop can handle arbitrary traffic. No real Ollama throughput or browser microphone test was run here; concurrency tests use mocked generation and real local HTTP/SQLite. The AI's validator cannot prove culinary correctness.