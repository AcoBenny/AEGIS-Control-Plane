# Avengers Asamble

Plugin privat pentru orchestrarea specialiștilor, verificarea dovezilor și QA în proiectele curente și viitoare.

## Principiul Expansiunii Contextuale (v0.4.3)
Când o informație pare incompletă, nu ne limităm la fragmentul izolat: căutăm indicii **înainte și după**, în definiții, excepții, cauze, dependențe și contraexemple. Verificăm exact domeniul și versiunea sursei, explicăm de ce indiciile schimbă sau confirmă interpretarea și ne oprim când dovezile sunt suficiente sau verificarea este blocată. Nu extindem contextul inutil și nu confundăm o ipoteză sau un test sintetic cu o validare independentă.

Funcționează în ANRE, debugging, QA, securitate, cercetare, limbaj, arhitectură și proiecte viitoare. Skill: `skills/context-expansion-reasoning/SKILL.md`.

## Propunere v0.4.4, nepublicată
Verificare nouă: contextul explicativ trebuie să fie în câmpul potrivit (sursă, A, B, C, paragraf). `semantic_field_alignment.py scan` detectează rotația de export; `recover` produce o copie nouă fără să modifice baremele sau fișierele originale. Avem dovadă în CKPT-048, dar testele nu certifică răspunsurile ANRE.
