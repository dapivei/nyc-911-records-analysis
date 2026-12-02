<script setup>
// Closing panel: the report, the repository and the code for each step. Cards are links (open in a new tab);
// hover or click a step to see its folder, how to run it and its walkthrough notebook. QR codes for the room.
import { computed, ref } from 'vue'
import qrReport from '@figures/slides/qr_report.png'
import qrRepo from '@figures/slides/qr_repo.png'

const REPO = 'https://github.com/dapivei/nyc-911-records-analysis'
const REPORT = `${REPO}/blob/main/outputs/reports/report.pdf`
const STEPS = [
  { id: 'ingestion', label: '00 Ingestion', path: 'src/ingestion', run: 'python -m src.ingestion.scrape_site … build_tables',
    nb: 'notebooks/00.data_ingestion.ipynb', what: 'scrape, download, extract text, build data/final/' },
  { id: 'processing', label: '01 Processing', path: 'src/processing', run: 'python -m src.processing.clean',
    nb: 'notebooks/01.process_pipeline.ipynb', what: 'dates, stamps, usable text, names → data/processed/' },
  { id: 'network', label: '02 Network · RQ1', path: 'src/analysis/network', run: 'python -m src.analysis.network.run',
    nb: 'notebooks/02.network_centrality.ipynb', what: 'co-occurrence network, null models, monthly networks' },
  { id: 'spatial', label: '03 Spatial · RQ2', path: 'src/analysis/spatial', run: 'python -m src.analysis.spatial.run',
    nb: 'notebooks/03.spatial_testing_patterns.ipynb', what: 'tax blocks, distance from the WTC site, timing' },
  { id: 'language', label: '04 Language · RQ3', path: 'src/analysis/language', run: 'python -m src.analysis.language.measures',
    nb: 'notebooks/04.language_analysis.ipynb', what: 'legal words, reassuring phrases, tone of health sentences' },
]
const sel = ref('network')
const step = computed(() => STEPS.find(s => s.id === sel.value))
const tree = p => `${REPO}/tree/main/${p}`
const blob = p => `${REPO}/blob/main/${p}`
</script>

<template>
  <div class="pl">
    <a class="card report" :href="REPORT" target="_blank" rel="noopener">
      <div class="kicker">Read</div>
      <div class="title">The full report</div>
      <div class="desc">README + reports 00–04 in one PDF: methods, every number, caveats</div>
      <div class="foot"><img :src="qrReport" class="qr" alt="QR code: link to the report PDF" /><span class="go">report.pdf ↗</span></div>
    </a>

    <a class="card repo" :href="REPO" target="_blank" rel="noopener">
      <div class="kicker">Reproduce</div>
      <div class="title">The repository</div>
      <div class="desc">data (Git LFS), code, notebooks, figures; every step checks itself with <span class="mono chipcode">verify.py</span></div>
      <div class="foot"><img :src="qrRepo" class="qr" alt="QR code: link to the repository" /><span class="go">github.com/dapivei/<br>nyc-911-records-analysis ↗</span></div>
    </a>

    <div class="card code">
      <div class="kicker">Explore the code</div>
      <div class="chips">
        <button v-for="s in STEPS" :key="s.id" class="chip" :class="{ on: sel === s.id }"
                @mouseenter="sel = s.id" @click="sel = s.id">{{ s.label }}</button>
      </div>
      <div class="detail">
        <div class="what">{{ step.what }}</div>
        <a class="line" :href="tree(step.path)" target="_blank" rel="noopener"><span class="k">code</span><span class="mono">{{ step.path }}/</span> ↗</a>
        <div class="line"><span class="k">run</span><span class="mono">{{ step.run }}</span></div>
        <a class="line" :href="blob(step.nb)" target="_blank" rel="noopener"><span class="k">walk</span><span class="mono">{{ step.nb }}</span> ↗</a>
      </div>
    </div>
  </div>
</template>

<style scoped>
.pl { display: grid; grid-template-columns: 1fr 1fr 1.55fr; gap: 12px; text-align: left; }
.card { display: flex; flex-direction: column; background: rgba(255,255,255,.95); color: #0b0b0b; border-radius: 12px;
        padding: 11px 13px; text-decoration: none !important; border-bottom: none !important;
        transition: transform .15s ease, box-shadow .15s ease; box-shadow: 0 4px 14px rgba(0,0,0,.25); }
a.card:hover { transform: translateY(-3px); box-shadow: 0 10px 22px rgba(0,0,0,.35); }
.kicker { font-size: 10.5px; letter-spacing: .08em; text-transform: uppercase; font-weight: 700; color: #2a78d6; }
.report .kicker { color: #eb6834; }
.code .kicker { color: #1fa97a; }
.title { font-size: 17px; font-weight: 700; margin-top: 1px; }
.desc { font-size: 11.5px; color: #52514e; line-height: 1.3; margin-top: 3px; }
.mono { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 10.5px; color: #0b0b0b; }
.chipcode { background: #ecebe7; padding: 0 4px; border-radius: 4px; }
.foot { display: flex; align-items: center; gap: 9px; margin-top: auto; padding-top: 8px; }
.qr { width: 74px; height: 74px; border-radius: 4px; }
.go { font-size: 11px; font-weight: 600; color: #2a78d6; line-height: 1.25; }
.chips { display: flex; flex-wrap: wrap; gap: 4px; margin: 6px 0 7px; }
.chip { font-size: 10.5px; padding: 2px 8px; border-radius: 999px; background: #f0efeb; color: #52514e; border: 1px solid #e4e3df; cursor: pointer; }
.chip.on { background: #1fa97a; color: white; border-color: #1fa97a; }
.detail { background: #f7f7f5; border-radius: 8px; padding: 7px 9px; }
.what { font-size: 11.5px; color: #0b0b0b; margin-bottom: 4px; }
.line { display: flex; align-items: baseline; gap: 6px; font-size: 11px; color: #0b0b0b; margin: 2px 0;
        text-decoration: none !important; border-bottom: none !important; }
a.line:hover .mono { color: #2a78d6; text-decoration: underline; }
.line .k { width: 30px; flex: none; font-size: 9.5px; text-transform: uppercase; letter-spacing: .06em; color: #8a8985; font-weight: 700; }

</style>
