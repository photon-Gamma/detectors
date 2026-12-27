# 光検出器の歴史: 年表と到達点

<!--
書き方
- 動画の年表・グラフ・表は、すべてこのファイルの表から描く。文と数値はここだけを直せばよい
- 「## 時代」: 場面 (hist_eras など) ごとのできごと。「ページ」は、そのできごとを出すページ (1 から)
- 「## 理想」: 理想の検出器の条件 (場面 hist_ideal)
- 「## 年表」: 指標が空のマスは、上の行と同じ指標の続き。到達点が — の行は、右の「その時点の到達点」を変えない
  「位置」は、年表の線の上か下のどちらに文字を置くか
- 「出典」は、下の「## 文献」の略記を ; で区切って書く。文献にない略記を書くと、動画を作る前に止まる
- マスの中の <br> で改行
-->

## 時代

| 場面 | ページ | 年 | できごと | 意味 | 出典 |
|---|---|---|---|---|---|
| hist_eras | 1 | 1800 | Herschel が赤外線を発見 | 光を「熱」として温度計で測った | Rogalski 2012 |
| hist_eras | 2 | 1887 | Hertz が光電効果を発見 | 紫外の光を当てると、放電が起きやすくなった | Hertz 1887 |
| hist_eras | 3 | 1889 | Elster と Geitel が可視光へ | アルカリ金属なら、目に見える光でも電気が流れた | Elster–Geitel |
| hist_eras | 4 | 1905 | Einstein の光量子 | 光は粒 (光子) として吸収され、1 個が電子 1 個を出す | Einstein 1905 |
| hist_vacuum | 1 | 1913 | Elster と Geitel の光電管 | 光電面から出た電子を電流として測る | PMT ハンドブック |
| hist_vacuum | 2 | 1930 | Kubetsky の多段の増倍管 | 二次電子を何段も重ねて増やす提案 | Lubsandorzhiev 2006 |
| hist_vacuum | 3 | 1936 | Zworykin らの光電子増倍管 | 多段の PMT を論文で発表 | Zworykin 1936 |
| hist_semi | 1 | 1940 | Ohl が pn 接合を発見 | シリコンに光を当てると電圧が出た | Riordan 1997 |
| hist_semi | 2 | 1950 | 西澤らの PIN ダイオード | 広い空乏層で光を吸収する | NAE 2022 |
| hist_semi | 4 | 1952 | 西澤のアバランシェ・フォトダイオード | 半導体の中でも電子を増やせるように | NAE 2022 |
| hist_semi | 5 | 1966 | McIntyre のなだれ増倍の雑音理論 | 増倍のゆらぎ (過剰雑音) を式にした | McIntyre 1966 |
| hist_hybrid | 1 | 1962 | White と Sheffield の提案 | 電子を半導体に打ち込んで増やす | Suyama 2002 |
| hist_hybrid | 2 | 1965 | Kalibjian が最初の HPD を実現 | −5 kV でゲイン 1200 | Kalibjian 1965; Suyama 2002 |
| hist_hybrid | 3 | 1995 | 市販の HPD へ (CERN の LAA と INFN) | Si フォトダイオードに打ち込み、1,000〜5,000 倍 | Anzivino 1995 |
| hist_hybrid | 4 | 1997 | 須山らの小型 HPD (AD 内蔵) | −8 kV となだれ増倍でゲイン 65,000 | Suyama 1997; Suyama 2002 |
| hist_hybrid | 5 | 2004 | 光電子 9 個までを区別 | 増倍のゆらぎが小さいことを示した | Suyama 2004 |
| hist_image | 1 | 1969 | Boyle と Smith が CCD を考案 | 電荷の井戸を順に送り、1 か所で読む (発表は 1970) | Boyle 1970 |
| hist_image | 2 | 1997 | CMOS イメージセンサの解説論文 | 画素ごとにアンプ。低い電力・低コスト・小型 | Fossum 1997 |
| hist_image | 3 | 2001 | 電子増倍 CCD (EMCCD) | 読み出す前に増やし、読み出しの雑音に勝つ | Jerram 2001; Hynecek 2001 |
| hist_image | 4 | 2017 | 増倍なしで光子数を数える CMOS | 100 万画素、室温 (Quanta Image Sensor) | Ma 2017 |
| hist_infrared | 1 | Si の限界 | 吸収できるのは波長 約 1.1 μm まで | もっと長い波長には、バンドギャップの小さい材料が要る | Rogalski 2012 |
| hist_infrared | 2 | 1959 | Lawson らが HgCdTe を作る | 混ぜる割合で、吸収端を 0.8〜13 μm で選べる | Lawson 1959 |
| hist_infrared | 3 | 1970 年代末 | 焦点面アレイ (FPA) | 検出器の列と読み出し回路を組み合わせる | Rogalski 2012 |
| hist_count | 1 | 1996 | Si SPAD で検出効率 50% 以上 | ガイガーモードの APD で光子を 1 個ずつ | Cova 1996 |
| hist_count | 2 | 2000 | SiPM (MPPC) | 小さな画素を並べ、光子の数を数える (2000 年前後) | Renker 2009 |
| hist_count | 3 | 2001 | SNSPD (超伝導ナノワイヤ) | 暗計数がほぼ 0。冷却が必要 | Gol'tsman 2001 |
| hist_count | 4 | 2008 | TES (超伝導転移端センサ) で 95% | 光子の数も区別できる。約 0.1 K に冷やす | Lita 2008 |

## 理想

| 指標 | 理想 | 意味 |
|---|---|---|
| 検出効率 | 100% | 入った光子が信号になる確率 |
| 暗計数・暗電流 | 0 | 光がないのに出る信号 |
| 時間ジッタ | 0 | 光子の到着と信号の時刻のずれの、ばらつき |
| 不感時間 | 0 | 1 個検出したあと、次を検出できない時間 |
| 光子数分解 | できる | 同時に来た光子の数を区別できる |
| 増倍・読み出しの雑音 | なし | 増倍のゆらぎやアンプの雑音で、信号がぼやけない |
| 波長範囲 | 広い | 紫外から赤外まで感度がある |
| 使いやすさ | 室温・大面積・多画素 | 冷却や高電圧が要らず、画素を並べられる |

## 年表

| 指標 | 理想 | 年 | できごと | 到達点 | 位置 | 出典 |
|---|---|---|---|---|---|---|
| 波長範囲 | 紫外〜赤外すべて | 1887 | Hertz<br>紫外で光電効果 | 紫外 | 上 | Hertz 1887 |
| | | 1889 | Elster・Geitel<br>可視光 | 紫外〜可視 | 下 | Elster–Geitel |
| | | 1959 | HgCdTe<br>〜13 μm | 紫外〜13 μm | 上 | Lawson 1959 |
| 単一光子を数える | 光子 1 個で必ず信号 | 1930 | PMT<br>(1930〜36) | PMT で可能に | 上 | Lubsandorzhiev 2006; Zworykin 1936 |
| | | 1965 | ガイガーモード APD<br>研究 (1960 年代) | — | 下 | Renker 2009 |
| | | 2000 | SiPM<br>(2000 年前後) | 固体で PMT 並み | 上 | Renker 2009 |
| | | 2001 | SNSPD<br>暗計数ほぼ 0 | 暗計数ほぼ 0 | 下 | Gol'tsman 2001 |
| 単一光子の検出効率 | 100% | 1996 | Si SPAD<br>50% 以上 | 50% 以上 | 上 | Cova 1996 |
| | | 2001 | SNSPD<br>約 20% | — | 下 | Gol'tsman 2001 |
| | | 2008 | TES<br>95% | 95% | 上 | Lita 2008 |
| | | 2013 | SNSPD<br>93% | — | 下 | Marsili 2013 |
| | | 2020 | SNSPD<br>98% | 98% | 上 | Reddy 2020 |
| 量子効率 (光子→電荷) | 1 | 1940 | Ohl<br>pn 接合 | 固体で光を電気に | 上 | Riordan 1997 |
| | | 1950 | 西澤ら<br>PIN | PIN | 下 | NAE 2022 |
| | | 1983 | Si フォトダイオード<br>外部 100% | 約 1 | 上 | Zalewski 1983 |
| | | 2022 | PQED<br>0.99997 | 0.99997 | 下 | Metrologia 2022 |
| 増倍・読み出しの雑音 | 雑音なし | 1936 | PMT<br>二次電子で増倍 | PMT | 上 | Zworykin 1936 |
| | | 1952 | 西澤<br>APD | — | 下 | NAE 2022 |
| | | 1965 | HPD<br>1 段で 1200 倍 | HPD (1 段で増倍) | 上 | Kalibjian 1965; Suyama 2002 |
| | | 1966 | McIntyre<br>雑音の理論 | — | 下 | McIntyre 1966 |
| | | 2001 | EMCCD<br>1 電子未満 | 読み出し 1 電子未満 | 下 | Mackay 2001 |
| | | 2017 | QIS<br>増倍なしで計数 | 増倍なしで計数 | 上 | Ma 2017 |
| 時間ジッタ | 0 ps | 2017 | SNSPD<br>14.8 ps | 14.8 ps | 上 | Esmaeil Zadeh 2017 |
| | | 2020 | SNSPD<br>2.6 ps | 2.6 ps | 下 | Korzh 2020 |
| 光子数分解 | 何個でも区別 | 1967 | HPD<br>1〜3 個を区別 | 3 個 (HPD) | 上 | Suyama 2002 |
| | | 2004 | HPD<br>9 個まで | 9 個 (HPD) | 上 | Suyama 2004 |
| | | 2005 | TES<br>効率 88% | TES で高効率 | 下 | Rosenberg 2005 |
| | | 2017 | QIS<br>室温 | 室温でも区別 | 上 | Ma 2017 |
| | | 2023 | 並列 SNSPD<br>92.5% | SNSPD でも区別 | 下 | Stasi 2023 |
| 多画素・使いやすさ | 室温・大面積・安価 | 1970 | CCD | CCD | 上 | Boyle 1970 |
| | | 1978 | 赤外 FPA<br>(1970 年代末) | — | 下 | Rogalski 2012 |
| | | 1997 | CMOS<br>イメージセンサ | CMOS で安価に | 上 | Fossum 1997 |

## 検出効率

| 年 | % | 検出器 | ラベル | 出典 |
|---|---|---|---|---|
| 1996 | 50 | SPAD | Si SPAD (50% 以上) | Cova 1996 |
| 2001 | 20 | SNSPD | SNSPD の初報 (約 20%) | Gol'tsman 2001 |
| 2008 | 95 | TES | TES (95%) | Lita 2008 |
| 2013 | 93 | SNSPD | SNSPD (93%) | Marsili 2013 |
| 2020 | 98 | SNSPD | SNSPD (98%) | Reddy 2020 |

## 現在の到達点

| 指標 | 最高の報告値 | 検出器 | 引き換えになるもの | 出典 |
|---|---|---|---|---|
| 量子効率 (光子→電荷) | 0.99997 | Si (PQED) | 増倍しない | Metrologia 2022 |
| 単一光子の検出効率 | 98% | SNSPD | 極低温 | Reddy 2020 |
| 時間ジッタ | 2.6 ps | SNSPD | 極低温・小さい面積 | Korzh 2020 |
| 光子数分解 | 効率 95% | TES | 約 0.1 K に冷却 | Lita 2008 |
| 室温での光子数分解 | 100 万画素 | CMOS (QIS) | 可視・近赤外だけ | Ma 2017 |
| 増倍のゆらぎ | 光電子 9 個を区別 | HPD | 約 −8 kV の高電圧 | Suyama 2004 |
| 室温・大面積の計数 | PMT 並み | SiPM (MPPC) | 暗計数が多い | Renker 2009 |

## 三つの道

| 道 | 流れ | ねらい | 残る課題 |
|---|---|---|---|
| 増倍して雑音に勝つ | PMT > APD > HPD > SPAD・SiPM > EMCCD | 光電子 1 個を、回路の雑音より大きな信号にする | 増倍のゆらぎ・暗計数 |
| 読み出しの雑音を消す | CCD > CMOS > QIS | 増やさずに、電子 1 個をそのまま読む | 速さ・波長の範囲 |
| 物理現象を変える | SNSPD > TES | 超伝導がこわれる変化で、光子 1 個を見る | 極低温への冷却 |

## 文献

| 略記 | 文献 |
|---|---|
| Rogalski 2012 | A. Rogalski, "History of infrared detectors", Opto-Electron. Rev. 20, 279 (2012) |
| Eisaman 2011 | M. D. Eisaman et al., Rev. Sci. Instrum. 82, 071101 (2011) |
| Hadfield 2009 | R. H. Hadfield, Nat. Photon. 3, 696 (2009) |
| Natarajan 2012 | C. M. Natarajan et al., Supercond. Sci. Technol. 25, 063001 (2012) |
| Hertz 1887 | H. Hertz, Ann. Phys. 267, 983 (1887) |
| Elster–Geitel | J. Elster と H. Geitel の研究 (1889〜93)。arXiv:2304.07121 による |
| Einstein 1905 | A. Einstein, Ann. Phys. 322, 132 (1905) |
| PMT ハンドブック | 浜松ホトニクス『光電子増倍管 その基礎と応用 第 4 版』 |
| Lubsandorzhiev 2006 | B. K. Lubsandorzhiev, "On the history of photomultiplier tube invention", arXiv:physics/0601159 (2006) |
| Zworykin 1936 | V. K. Zworykin, G. A. Morton, L. Malter, Proc. IRE 24, 351 (1936) |
| Riordan 1997 | M. Riordan, L. Hoddeson, IEEE Spectrum 34(6), 46 (1997) (解説記事) |
| NAE 2022 | NAE Memorial Tributes 24 (2022), 西澤潤一の項 (追悼記事。論文ではない) |
| Lawson 1959 | W. D. Lawson et al., J. Phys. Chem. Solids 9, 325 (1959) |
| McIntyre 1966 | R. J. McIntyre, IEEE Trans. Electron Devices ED-13, 164 (1966) |
| Kalibjian 1965 | R. Kalibjian, "A phototube using a diode as a multiplier element", IEEE Trans. Nucl. Sci. NS-12, No. 4, 367 (1965) (須山 2002 の引用による) |
| Anzivino 1995 | G. Anzivino et al., "Review of the hybrid photo diode tube (HPD) an advanced light detector for physics", Nucl. Instrum. Methods A 365, 76 (1995), doi:10.1016/0168-9002(95)00486-6 |
| Suyama 1997 | M. Suyama et al., "A Compact Hybrid Photodetector", IEEE Trans. Nucl. Sci. NS-44, No. 3 (1997) (須山 2002 の引用による) |
| Suyama 2002 | M. Suyama, 博士論文 (2002), 2.1〜2.2 節 |
| Suyama 2004 | M. Suyama et al., IEEE Trans. Nucl. Sci. 51, 1056 (2004) |
| Boyle 1970 | W. S. Boyle, G. E. Smith, Bell Syst. Tech. J. 49, 587 (1970) |
| Zalewski 1983 | E. F. Zalewski, C. R. Duda, "Silicon photodiode device with 100% external quantum efficiency", Appl. Opt. 22, 2867 (1983) |
| Cova 1996 | S. Cova et al., Appl. Opt. 35, 1956 (1996) |
| Fossum 1997 | E. R. Fossum, IEEE Trans. Electron Devices 44, 1689 (1997) |
| Gol'tsman 2001 | G. N. Gol'tsman et al., Appl. Phys. Lett. 79, 705 (2001) |
| Jerram 2001 | P. Jerram et al., Proc. SPIE 4306, 178 (2001) |
| Hynecek 2001 | J. Hynecek, IEEE Trans. Electron Devices 48, 2238 (2001) |
| Mackay 2001 | C. D. Mackay et al., Proc. SPIE 4306, 289 (2001) |
| Rosenberg 2005 | D. Rosenberg et al., Phys. Rev. A 71, 061803 (2005) |
| Lita 2008 | A. E. Lita, A. J. Miller, S. W. Nam, Opt. Express 16, 3032 (2008) |
| Renker 2009 | D. Renker, E. Lorenz, JINST 4, P04004 (2009) |
| Marsili 2013 | F. Marsili et al., Nat. Photon. 7, 210 (2013) |
| Esmaeil Zadeh 2017 | I. Esmaeil Zadeh et al., APL Photonics 2, 111301 (2017) |
| Ma 2017 | J. Ma et al., Optica 4, 1474 (2017) |
| Reddy 2020 | D. V. Reddy et al., Optica 7, 1649 (2020) |
| Korzh 2020 | B. Korzh et al., Nat. Photon. 14, 250 (2020) |
| Metrologia 2022 | Metrologia (2022), doi:10.1088/1681-7575/ac604b |
| Stasi 2023 | L. Stasi et al., Phys. Rev. Applied 19, 064041 (2023) |
