# Riferimenti grafici dello stack

## Schema adottato: Draw.io

[Tech-Stack-fixed.drawio](Tech-Stack-fixed.drawio) è il file originale fornito da Paolo. La pagina **Stack editabile** è il riferimento autorevole per disposizione, nomi, colori, etichette e collegamenti del sito. La seconda pagina rimane conservata nel file originale.

[tech-stack-drawio-reference.png](tech-stack-drawio-reference.png) è l'esportazione della pagina editabile prima della pulizia, per confronti visivi.

Il sito usa [tech-stack.json](../../src/data/tech-stack.json), generato con:

```bash
python scripts/import-stack-drawio.py
python scripts/import-stack-drawio.py --check
```

L'importazione conserva le coordinate e l'ordine dei gruppi originali. Rimuove i tre autocollegamenti accidentali interni ai pallini, riaggancia l'estremità libera di 3D Modeling a NVIDIA e quella di Proxmox a Splunk, e raddrizza il segmento spezzato di quest'ultimo ramo. I collegamenti terminano sugli anelli dei prodotti, anche quando nel file erano agganciati alle etichette o a singoli cerchi del gruppo. Il file originale resta invariato; il dettaglio delle correzioni è registrato nei dati generati.

Non ridisporre automaticamente i nodi e non ripristinare collegamenti appartenenti alle versioni precedenti del sito. Le animazioni e l'evidenziazione dei vicini sono applicate da [TechStack.astro](../../src/components/TechStack.astro).

## Alternativa archiviata

[stack-alternativo.png](stack-alternativo.png) è l'immagine originale fornita da Paolo come alternativa da valutare se si decide di ripensare la sezione Stack del sito.

La proposta usa un nodo centrale, categorie distinte per colore e rami curvi che raggruppano servizi e strumenti. È un riferimento per una possibile revisione futura; testi, servizi e collegamenti andranno allineati allo stack effettivo quando verrà adottata.
