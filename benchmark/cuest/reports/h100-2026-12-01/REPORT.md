# cuEST benchmark results

Synchronized host latency includes official GPU4PySCF adapter overhead. Tracing runs are diagnostic and excluded from timings.

| Case/operator | GPU4PySCF median ms | cuEST median ms | Max abs error | Pass |
|---|---:|---:|---:|---|
| benzene-pbe0-def2-svp-gradient | 164.2567 | 119.5922 | 2.7748470188271313e-11 | True |
| benzene-pbe0-def2-svp-hcore | 21.4514 | 5.7464 | 9.894383337145539e-12 | True |
| benzene-pbe0-def2-svp-j | 2.2693 | 0.6509 | 9.755887854769811e-12 | True |
| benzene-pbe0-def2-svp-jk | 1.2761 | 2.0346 | 1.4447110174842237e-11 | True |
| benzene-pbe0-def2-svp-k | 0.7670 | 1.4505 | 4.809319609222484e-12 | True |
| benzene-pbe0-def2-svp-overlap | 4.1223 | 0.4326 | 3.688801345922501e-14 | True |
| benzene-pbe0-def2-svp-xc | 17.1885 | 28.5279 | 2.4513724383723456e-13 | True |
| benzene-pbe0-def2-tzvp-gradient | 189.4698 | 480.1218 | 2.1045387654794467e-11 | True |
| benzene-pbe0-def2-tzvp-hcore | 17.8514 | 62.0046 | 8.944739974296059e-11 | True |
| benzene-pbe0-def2-tzvp-j | 5.2273 | 0.6906 | 5.189448870623892e-11 | True |
| benzene-pbe0-def2-tzvp-jk | 2.2372 | 6.2464 | 8.274980700662127e-11 | True |
| benzene-pbe0-def2-tzvp-k | 3.1607 | 13.0079 | 1.1082690321018163e-11 | True |
| benzene-pbe0-def2-tzvp-overlap | 6.1503 | 0.7173 | 1.0858549295757922e-13 | True |
| benzene-pbe0-def2-tzvp-xc | 19.2296 | 22.6653 | 8.879235815508348e-13 | True |
| ethanol-hf-def2-svp-gradient | 79.1468 | 45.2486 | 4.04387634489467e-12 | True |
| ethanol-hf-def2-svp-hcore | 11.7935 | 5.3104 | 1.7581935902726906e-11 | True |
| ethanol-hf-def2-svp-j | 1.7931 | 0.5456 | 8.234413151342324e-12 | True |
| ethanol-hf-def2-svp-jk | 1.1298 | 1.9868 | 2.2215118633539532e-11 | True |
| ethanol-hf-def2-svp-k | 0.6502 | 1.3955 | 9.271472478644682e-13 | True |
| ethanol-hf-def2-svp-overlap | 4.0584 | 0.4246 | 1.5605211892665005e-13 | True |
| ethanol-hf-def2-tzvp-gradient | 119.0423 | 359.7793 | 2.439115576180484e-11 | True |
| ethanol-hf-def2-tzvp-hcore | 17.0976 | 61.2952 | 1.213253413533969e-10 | True |
| ethanol-hf-def2-tzvp-j | 3.4314 | 0.6813 | 1.6623147303107544e-11 | True |
| ethanol-hf-def2-tzvp-jk | 1.0916 | 2.2171 | 1.7717383116178098e-11 | True |
| ethanol-hf-def2-tzvp-k | 0.6413 | 1.5037 | 1.567634910770721e-12 | True |
| ethanol-hf-def2-tzvp-overlap | 5.8589 | 0.7030 | 3.777909105470091e-13 | True |
| hi-hf-def2-svp-gradient | 250.4004 | 77.7989 | 2.0837997993794488e-11 | True |
| hi-hf-def2-svp-hcore | 27.3322 | 12.1742 | 2.3062725063027756e-09 | True |
| hi-hf-def2-svp-j | 2.7100 | 0.9133 | 7.452871653157445e-12 | True |
| hi-hf-def2-svp-jk | 7.3666 | 2.3302 | 1.1510792319313623e-12 | True |
| hi-hf-def2-svp-k | 7.2996 | 12.2316 | 2.379537539232146e-13 | True |
| hi-hf-def2-svp-overlap | 5.4504 | 0.4159 | 8.881784197001252e-16 | True |
| hi-hf-def2-tzvp-gradient | 1553.5884 | 387.1931 | 2.2327828474999478e-10 | True |
| hi-hf-def2-tzvp-hcore | 43.7775 | 69.2401 | 7.433100591924813e-06 | True |
| hi-hf-def2-tzvp-j | 3.3784 | 1.1432 | 4.686029342337861e-12 | True |
| hi-hf-def2-tzvp-jk | 0.8100 | 2.1618 | 2.7426949600339867e-12 | True |
| hi-hf-def2-tzvp-k | 0.4718 | 1.4401 | 1.9223511671384585e-13 | True |
| hi-hf-def2-tzvp-overlap | 7.6265 | 0.6856 | 2.172957994095448e-15 | True |
| tamoxifen-pbe0-def2-svp-gradient | 626.0156 | 759.9734 | 5.576223927050705e-10 | True |
| tamoxifen-pbe0-def2-svp-hcore | 18.2745 | 18.4808 | 9.664251449923707e-11 | True |
| tamoxifen-pbe0-def2-svp-j | 85.5786 | 6.3265 | 1.5295142929971917e-10 | True |
| tamoxifen-pbe0-def2-svp-jk | 37.8410 | 67.5239 | 9.76974945388065e-10 | True |
| tamoxifen-pbe0-def2-svp-k | 33.3087 | 58.4109 | 7.667355639284779e-11 | True |
| tamoxifen-pbe0-def2-svp-overlap | 67.2998 | 5.0544 | 1.7925951859920826e-12 | True |
| tamoxifen-pbe0-def2-svp-xc | 65.0227 | 66.5947 | 5.7980287238024175e-12 | True |
| vitamin_c-pbe0-def2-svp-gradient | 195.3652 | 180.8263 | 3.40527606113028e-11 | True |
| vitamin_c-pbe0-def2-svp-hcore | 13.4557 | 5.6623 | 5.594320297066935e-11 | True |
| vitamin_c-pbe0-def2-svp-j | 5.6042 | 0.5835 | 7.58682006107847e-11 | True |
| vitamin_c-pbe0-def2-svp-jk | 1.6687 | 4.6130 | 1.2073186894667742e-10 | True |
| vitamin_c-pbe0-def2-svp-k | 1.1699 | 2.2781 | 4.084121929537332e-12 | True |
| vitamin_c-pbe0-def2-svp-overlap | 4.4065 | 0.4225 | 8.276472054284071e-13 | True |
| vitamin_c-pbe0-def2-svp-xc | 24.6084 | 37.6697 | 1.6342482922482304e-12 | True |
| water-hf-def2-svp-gradient | 70.7221 | 39.1515 | 6.616929226765933e-14 | True |
| water-hf-def2-svp-hcore | 10.8038 | 5.2272 | 2.561506562415161e-12 | True |
| water-hf-def2-svp-j | 1.6288 | 0.5377 | 2.1602719613156296e-12 | True |
| water-hf-def2-svp-jk | 0.8216 | 1.6047 | 2.8350655156827997e-12 | True |
| water-hf-def2-svp-k | 0.4916 | 1.1900 | 3.6462499686251704e-13 | True |
| water-hf-def2-svp-overlap | 3.8732 | 0.4231 | 9.992007221626409e-16 | True |
| water-hf-def2-tzvp-gradient | 107.5872 | 339.5242 | 2.3496760093166813e-12 | True |
| water-hf-def2-tzvp-hcore | 15.8182 | 60.9685 | 3.780253887697427e-11 | True |
| water-hf-def2-tzvp-j | 2.8144 | 0.6767 | 4.597211500367848e-12 | True |
| water-hf-def2-tzvp-jk | 1.3714 | 1.7999 | 5.638156608256395e-12 | True |
| water-hf-def2-tzvp-k | 0.4488 | 1.1037 | 1.2079226507921703e-12 | True |
| water-hf-def2-tzvp-overlap | 9.2882 | 0.9381 | 1.9845236565174673e-15 | True |
| water-pbe0-def2-svp-pcm-gradient | 105.3873 | 124.9057 | 1.3312267954646018e-13 | True |
| water-pbe0-def2-svp-pcm-hcore | 10.7924 | 5.2449 | 2.561506562415161e-12 | True |
| water-pbe0-def2-svp-pcm-j | 1.6237 | 0.5432 | 2.192024339819909e-12 | True |
| water-pbe0-def2-svp-pcm-jk | 7.3748 | 14.8803 | 1.0382805726294464e-12 | True |
| water-pbe0-def2-svp-pcm-k | 0.4903 | 1.1834 | 4.618527782440651e-13 | True |
| water-pbe0-def2-svp-pcm-overlap | 3.8380 | 0.4115 | 9.992007221626409e-16 | True |
| water-pbe0-def2-svp-pcm-pcm | 5.6798 | 12.0548 | 3.9881292712706795e-15 | True |
| water-pbe0-def2-svp-pcm-xc | 8.6765 | 45.6315 | 5.1514348342607263e-14 | True |
| water-pbe0-def2-tzvp-pcm-gradient | 323.9239 | 1027.2277 | 2.2451762671238384e-12 | True |
| water-pbe0-def2-tzvp-pcm-hcore | 15.4939 | 61.4762 | 3.780253887697427e-11 | True |
| water-pbe0-def2-tzvp-pcm-j | 2.8131 | 0.6754 | 7.283063041541027e-13 | True |
| water-pbe0-def2-tzvp-pcm-jk | 0.8301 | 1.8072 | 1.0800249583553523e-12 | True |
| water-pbe0-def2-tzvp-pcm-k | 0.4496 | 1.1043 | 1.3642420526593924e-12 | True |
| water-pbe0-def2-tzvp-pcm-overlap | 70.6225 | 0.9293 | 1.9845236565174673e-15 | True |
| water-pbe0-def2-tzvp-pcm-pcm | 8.0525 | 123.8506 | 2.699229728619912e-15 | True |
| water-pbe0-def2-tzvp-pcm-xc | 8.2364 | 17.0055 | 5.684341886080802e-14 | True |

## Application comparisons

| Case | Energy difference Eh | Gradient max abs Eh/Bohr | Pass |
|---|---:|---:|---|
| benzene-pbe0-def2-svp | 8.537881512893364e-11 | 1.1536428701219847e-08 | True |
| benzene-pbe0-def2-tzvp | 5.9685589803848416e-12 | 1.2509315538977717e-07 | True |
| ethanol-hf-def2-svp | 5.9117155615240335e-12 | 4.049205415412871e-12 | True |
| ethanol-hf-def2-tzvp | 3.581135388230905e-12 | 2.5758506438933182e-11 | True |
| hi-hf-def2-svp | 4.588969204633031e-09 | 6.0822458181064576e-12 | True |
| hi-hf-def2-tzvp | 6.713999596286158e-07 | 2.298815804380183e-09 | False |
| tamoxifen-pbe0-def2-svp | 2.3637767299078405e-09 | 3.9396180895323596e-07 | True |
| vitamin_c-pbe0-def2-svp | 1.1186784831807017e-10 | 8.777811508764444e-07 | True |
| water-hf-def2-svp | 4.646949491871055e-12 | 9.992007221626409e-13 | True |
| water-hf-def2-tzvp | 1.8616219676914625e-12 | 1.0471623568264476e-12 | True |
| water-pbe0-def2-svp-pcm | 8.981260180007666e-12 | 4.976022454326878e-08 | True |
| water-pbe0-def2-tzvp-pcm | 5.4427573559223674e-12 | 3.906163599937118e-07 | True |

## Coverage

146 distinct wrapper/input signatures captured. See operator_inventory.json and per-case api_calls.json.

Independent replay: overlap, hcore, J, K, J/K, XC, PCM and total analytic gradient when available. Replay uses the same saved density and MO state. Individual gradient suboperators are captured but not independently replayed. Raw pointer shapes remain unresolved; Python wrapper tensor shapes are observed.

The fixed geometries are test inputs, not claimed optimized structures or a statistically representative user workload distribution.
