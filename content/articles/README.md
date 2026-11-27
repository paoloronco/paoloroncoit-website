# Articoli e post

- [`it/`](./it/) contiene gli articoli italiani pubblicati su `/writing/...`.
- [`en/`](./en/) contiene le rispettive traduzioni pubblicate su `/en/writing/...`.
- [`_template.md.txt`](./_template.md.txt) è il modello per creare un articolo.

Per aggiungere un articolo, copia il modello in `it/<slug>.md`, rinominalo con uno slug descrittivo e compila frontmatter e testo. Quando esiste la traduzione, crea in `en/` un file con esattamente lo stesso nome. Usa `draft: true` per non pubblicare una bozza.

Le immagini richiamate dal Markdown vanno in `public/posts/<slug>/` e si usano con un percorso come `/posts/<slug>/immagine.png`.

Ogni articolo richiede una macro-categoria nel campo `category`, uguale nelle due lingue:

- `security`: Cybersecurity
- `ai`: AI & LLM
- `cloud`: Cloud & Homelab
- `automation`: Automazione
- `development`: Software & Web
- `hardware`: Hardware & IoT

Scegli la categoria in base all'argomento principale dell'articolo. I `tags` restano parole chiave specifiche, ricercabili nell'archivio e visibili nell'articolo; non generano altri filtri.
