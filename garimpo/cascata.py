"""Gera uma imagem de cascata (waterfall) com os indicativos marcados."""
import numpy as np


def salva_png(skimmer, caminho, titulo='Garimpo CW'):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    if not skimmer.historico:
        raise ValueError('Sem histórico: ative guardar_historico antes de processar.')
    h = np.concatenate(skimmer.historico)
    freqs = skimmer.esp.freqs[skimmer.bins]
    seg = h.shape[0] * skimmer.esp.ms_por_quadro / 1000
    rf = np.array([skimmer.freq_rf_khz(i) for i in skimmer.bins])

    lo, hi = np.percentile(h, [20, 99.7])
    fig, ax = plt.subplots(figsize=(13, 7), dpi=110)
    ax.imshow(h, aspect='auto', origin='upper', cmap='magma', vmin=lo, vmax=hi,
              extent=[rf[0], rf[-1], seg, 0], interpolation='nearest')
    t0 = skimmer.relogio or 0
    for s in skimmer.spots:
        y = s.hora - t0
        cor = '#3ddc84' if s.br else '#7fd3ff'
        ax.annotate(f"{s.indicativo}\n{s.wpm} WPM", (s.freq_khz, y), color=cor,
                    fontsize=9, fontweight='bold', ha='left', va='center',
                    xytext=(6, 0), textcoords='offset points',
                    bbox=dict(boxstyle='round,pad=0.2', fc='black', alpha=0.6, lw=0))
    ax.set_xlabel('Frequência (kHz)')
    ax.set_ylabel('Tempo (s)')
    ax.set_title(f'{titulo} — {len(skimmer.spots)} indicativos (verde = Brasil)')
    fig.tight_layout()
    fig.savefig(caminho)
    plt.close(fig)
