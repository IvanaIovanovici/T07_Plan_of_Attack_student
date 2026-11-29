# Hand-over: verification plan for TMR-Lite and SKB-Stream

Ioana Marin (DV lead), 14.10.2026

Avem nevoie de planul de verificare (vplan) pentru ambele blocuri, legat de cerintele aprobate.

## Ce gasiti aici
- `inputs/requirements_tracker_export.csv` - export din tracker (separator `;`). Rezumatele sunt scrise de oameni diferiti, nu sunt textul din datasheet. Statusurile nu sunt toate la zi.
- `emails/thread_requirements_review.txt` - rezultatul review-ului din iunie. E mai nou decat tracker-ul.
- `inputs/tmr_datasheet.pdf`, `inputs/skb_datasheet.pdf` - sursa textului exact al cerintelor.
- `inputs/vplan_template.md` - campurile unui rand de plan; `seed/one_example.vplan.jsonl` - un rand complet, ca exemplu.

## Ce trebuie sa iasa
1. Lista cerintelor in scope, fiecare legata de: cheia din tracker, textul exact din datasheet (pagina + citat).
2. Randurile de plan pentru toate cerintele in scope, inclusiv cele care nu se pot inchide pe blocul livrat (cu waiver si motiv).
3. Matricea de trasabilitate cerinta -> randuri, generata de script.
4. `DECISIONS.md`: fiecare cerinta scoasa din scope sau adaugata, cu sursa (tracker, mail, datasheet) si de ce acea sursa castiga.
