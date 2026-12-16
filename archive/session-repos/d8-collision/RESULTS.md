# Reduced-width equal-output cost (fixed layout)

Evaluations per equal-output pair found by distinguished-point walks; random-function expectation 2^(4u).

| u (bits/word) | state bits | R | trials | evaluations per pair | ratio to 2^(4u) |
|---|---|---|---|---|---|
| 4 | 32 | 24 | 3/3 | 1.23e+05, 7.04e+04, 1.32e+05 | 1.88, 1.07, 2.01 |
| 4 | 32 | 32 | 3/3 | 6.91e+04, 1.47e+05, 1.68e+05 | 1.05, 2.24, 2.56 |
| 4 | 32 | 64 | 3/3 | 6.18e+04, 7.69e+04, 3.73e+04 | 0.94, 1.17, 0.57 |
| 6 | 48 | 24 | 3/3 | 2.02e+07, 1.28e+07, 2.92e+07 | 1.20, 0.77, 1.74 |
| 6 | 48 | 32 | 3/3 | 1.48e+07, 1.91e+07, 3.04e+07 | 0.88, 1.14, 1.81 |
| 6 | 48 | 64 | 3/3 | 4.84e+07, 6.51e+06, 3.13e+07 | 2.88, 0.39, 1.87 |
| 8 | 64 | 24 | 3/3 | 4.77e+09, 4.44e+09, 7.1e+09 | 1.11, 1.03, 1.65 |
| 8 | 64 | 32 | 3/3 | 2.74e+09, 3.6e+09, 7.21e+09 | 0.64, 0.84, 1.68 |
| 8 | 64 | 64 | 2/3 | 7.75e+09, 5.34e+09 | 1.80, 1.24 |

## Unread-words control (R < 8): inputs agreeing on the read words give equal output trivially

| u | R | evaluations |
|---|---|---|
| 4 | 0 | 2 |
| 4 | 1 | 2 |
| 4 | 2 | 2 |
| 4 | 3 | 2 |
| 4 | 4 | 2 |
| 4 | 5 | 2 |
| 4 | 6 | 2 |
| 4 | 7 | 2 |
| 6 | 0 | 2 |
| 6 | 1 | 2 |
| 6 | 2 | 2 |
| 6 | 3 | 2 |
| 6 | 4 | 2 |
| 6 | 5 | 2 |
| 6 | 6 | 2 |
| 6 | 7 | 2 |
| 8 | 0 | 2 |
| 8 | 1 | 2 |
| 8 | 2 | 2 |
| 8 | 3 | 2 |
| 8 | 4 | 2 |
| 8 | 5 | 2 |
| 8 | 6 | 2 |
| 8 | 7 | 2 |

## Random-table control

- {"width": 4, "trial": 1, "evaluations": 67507, "collision": true, "seconds": 0.0013347489875741303}
- {"width": 4, "trial": 2, "evaluations": 58698, "collision": true, "seconds": 0.0010802399774547666}
- {"width": 4, "trial": 3, "evaluations": 125681, "collision": true, "seconds": 0.0013848189846612513}
- {"width": 4, "trial": 4, "evaluations": 84634, "collision": true, "seconds": 0.001856170012615621}
- {"width": 4, "trial": 5, "evaluations": 74230, "collision": true, "seconds": 0.001873542001703754}
- {"width": 4, "trial": 6, "evaluations": 104476, "collision": true, "seconds": 0.0006516480061691254}
- {"width": 4, "trial": 7, "evaluations": 75451, "collision": true, "seconds": 0.001758108992362395}
- {"width": 4, "trial": 8, "evaluations": 82682, "collision": true, "seconds": 0.0004794510023202747}
- {"width": 4, "trial": 9, "evaluations": 42402, "collision": true, "seconds": 0.0002826330019161105}
- {"width": 4, "trial": 10, "evaluations": 218820, "collision": true, "seconds": 0.0018692970043048263}
- {"width": 4, "trial": 11, "evaluations": 127873, "collision": true, "seconds": 0.00084124700515531}
- {"width": 4, "trial": 12, "evaluations": 26467, "collision": true, "seconds": 0.00015765600255690515}
- {"width": 4, "trial": 13, "evaluations": 34063, "collision": true, "seconds": 0.00019936799071729183}
- {"width": 4, "trial": 14, "evaluations": 50623, "collision": true, "seconds": 0.0015894950192887336}
- {"width": 4, "trial": 15, "evaluations": 56890, "collision": true, "seconds": 0.0003424279857426882}
- {"width": 4, "trial": 16, "evaluations": 64771, "collision": true, "seconds": 0.001606458012247458}
- {"width": 4, "trial": 17, "evaluations": 54468, "collision": true, "seconds": 0.0003258840006310493}
- {"width": 4, "trial": 18, "evaluations": 169885, "collision": true, "seconds": 0.0012823120050597936}
- {"width": 4, "trial": 19, "evaluations": 50049, "collision": true, "seconds": 0.0002980929857585579}
- {"width": 4, "trial": 20, "evaluations": 109696, "collision": true, "seconds": 0.0006620469794142991}
- {"width": 4, "trial": 21, "evaluations": 83666, "collision": true, "seconds": 0.0005039759853389114}
- {"width": 4, "trial": 22, "evaluations": 102875, "collision": true, "seconds": 0.0006212469888851047}
- {"width": 4, "trial": 23, "evaluations": 87440, "collision": true, "seconds": 0.0004966119886375964}
- {"width": 4, "trial": 24, "evaluations": 39895, "collision": true, "seconds": 0.00022150398581288755}
- {"width": 4, "trial": 25, "evaluations": 83781, "collision": true, "seconds": 0.00048254799912683666}
- {"width": 4, "trial": 26, "evaluations": 68264, "collision": true, "seconds": 0.000398614996811375}
- {"width": 4, "trial": 27, "evaluations": 99296, "collision": true, "seconds": 0.0005852019821759313}
- {"width": 4, "trial": 28, "evaluations": 56014, "collision": true, "seconds": 0.000303708016872406}
- {"width": 4, "trial": 29, "evaluations": 87263, "collision": true, "seconds": 0.0005158820131327957}
- {"width": 4, "trial": 30, "evaluations": 61755, "collision": true, "seconds": 0.0003558010212145746}
- {"width": 4, "trial": 31, "evaluations": 104337, "collision": true, "seconds": 0.0006429310014937073}
- {"width": 4, "trial": 32, "evaluations": 26052, "collision": true, "seconds": 0.0001584579877089709}
- {"width": 4, "trial": 33, "evaluations": 26680, "collision": true, "seconds": 0.00015859800623729825}
- {"width": 4, "trial": 34, "evaluations": 110189, "collision": true, "seconds": 0.0007059710042085499}
- {"width": 4, "trial": 35, "evaluations": 244391, "collision": true, "seconds": 0.0022629050072282553}
- {"width": 4, "trial": 36, "evaluations": 63659, "collision": true, "seconds": 0.0003551580011844635}
- {"width": 4, "trial": 37, "evaluations": 95852, "collision": true, "seconds": 0.0018130859825760126}
- {"width": 4, "trial": 38, "evaluations": 20283, "collision": true, "seconds": 0.00013352898531593382}
- {"width": 4, "trial": 39, "evaluations": 140244, "collision": true, "seconds": 0.002379905025009066}
- {"width": 4, "trial": 40, "evaluations": 11763, "collision": true, "seconds": 8.714600699022412e-05}
- {"width": 4, "trial": 41, "evaluations": 27858, "collision": true, "seconds": 0.0013967010017950088}
- {"width": 4, "trial": 42, "evaluations": 141538, "collision": true, "seconds": 0.0010122460080310702}
- {"width": 4, "trial": 43, "evaluations": 46297, "collision": true, "seconds": 0.0002905610017478466}
- {"width": 4, "trial": 44, "evaluations": 34062, "collision": true, "seconds": 0.0002037759986706078}
- {"width": 4, "trial": 45, "evaluations": 76628, "collision": true, "seconds": 0.00043338898103684187}
- {"width": 4, "trial": 46, "evaluations": 86881, "collision": true, "seconds": 0.0005210980016272515}
- {"width": 4, "trial": 47, "evaluations": 105362, "collision": true, "seconds": 0.0006272199971135706}
- {"width": 4, "trial": 48, "evaluations": 122445, "collision": true, "seconds": 0.0007941130024846643}
- {"width": 4, "trial": 49, "evaluations": 120421, "collision": true, "seconds": 0.0007871199923101813}
- {"width": 4, "trial": 50, "evaluations": 142566, "collision": true, "seconds": 0.0009687579877208918}
- {"width": 4, "trial": 51, "evaluations": 49760, "collision": true, "seconds": 0.00028380300500430167}
- {"width": 4, "trial": 52, "evaluations": 67468, "collision": true, "seconds": 0.0016567950078751892}
- {"width": 4, "trial": 53, "evaluations": 94173, "collision": true, "seconds": 0.0005564839811995625}
- {"width": 4, "trial": 54, "evaluations": 101625, "collision": true, "seconds": 0.001832539972383529}
- {"width": 4, "trial": 55, "evaluations": 39723, "collision": true, "seconds": 0.0014974270015954971}
- {"width": 4, "trial": 56, "evaluations": 135966, "collision": true, "seconds": 0.0009609360131435096}
- {"width": 4, "trial": 57, "evaluations": 119700, "collision": true, "seconds": 0.002060621016426012}
- {"width": 4, "trial": 58, "evaluations": 51087, "collision": true, "seconds": 0.0003018600109498948}
- {"width": 4, "trial": 59, "evaluations": 186877, "collision": true, "seconds": 0.0014588799967896193}
- {"width": 4, "trial": 60, "evaluations": 115851, "collision": true, "seconds": 0.0007355900015681982}
- {"width": 4, "trial": 61, "evaluations": 50055, "collision": true, "seconds": 0.0002920909901149571}
- {"width": 4, "trial": 62, "evaluations": 82482, "collision": true, "seconds": 0.000471214996650815}
- {"width": 4, "trial": 63, "evaluations": 117190, "collision": true, "seconds": 0.000732286978745833}
- {"width": 4, "trial": 64, "evaluations": 66334, "collision": true, "seconds": 0.0003721069952007383}
- {"width": 4, "trial": 65, "evaluations": 43121, "collision": true, "seconds": 0.0002452569897286594}
- {"width": 4, "trial": 66, "evaluations": 62910, "collision": true, "seconds": 0.0003404559975024313}
- {"width": 4, "trial": 67, "evaluations": 64791, "collision": true, "seconds": 0.0003516540164127946}
- {"width": 4, "trial": 68, "evaluations": 65730, "collision": true, "seconds": 0.00036130601074546576}
- {"width": 4, "trial": 69, "evaluations": 123378, "collision": true, "seconds": 0.0008026240102481097}
- {"width": 4, "trial": 70, "evaluations": 153273, "collision": true, "seconds": 0.0010637410159688443}
- {"width": 4, "trial": 71, "evaluations": 45992, "collision": true, "seconds": 0.00026238299324177206}
- {"width": 4, "trial": 72, "evaluations": 95437, "collision": true, "seconds": 0.0006009879871271551}
- {"width": 4, "trial": 73, "evaluations": 79205, "collision": true, "seconds": 0.0004409929970279336}
- {"width": 4, "trial": 74, "evaluations": 16311, "collision": true, "seconds": 9.097499423660338e-05}
- {"width": 4, "trial": 75, "evaluations": 39522, "collision": true, "seconds": 0.0002220570167992264}
- {"width": 4, "trial": 76, "evaluations": 44372, "collision": true, "seconds": 0.00024797397782094777}
- {"width": 4, "trial": 77, "evaluations": 13583, "collision": true, "seconds": 8.191700908355415e-05}
- {"width": 4, "trial": 78, "evaluations": 73921, "collision": true, "seconds": 0.00044576599611900747}
- {"width": 4, "trial": 79, "evaluations": 99726, "collision": true, "seconds": 0.0005886629805900156}
- {"width": 4, "trial": 80, "evaluations": 70361, "collision": true, "seconds": 0.0016927809920161963}
- {"width": 4, "trial": 81, "evaluations": 103886, "collision": true, "seconds": 0.0006473139801528305}
- {"width": 4, "trial": 82, "evaluations": 55978, "collision": true, "seconds": 0.001540757977636531}
- {"width": 4, "trial": 83, "evaluations": 92284, "collision": true, "seconds": 0.0005313830042723566}
- {"width": 4, "trial": 84, "evaluations": 25078, "collision": true, "seconds": 0.00017417100025340915}
- {"width": 4, "trial": 85, "evaluations": 33904, "collision": true, "seconds": 0.0001990529999602586}
- {"width": 4, "trial": 86, "evaluations": 27651, "collision": true, "seconds": 0.000170387007528916}
- {"width": 4, "trial": 87, "evaluations": 68887, "collision": true, "seconds": 0.00038456000038422644}
- {"width": 4, "trial": 88, "evaluations": 51497, "collision": true, "seconds": 0.00030433799838647246}
- {"width": 4, "trial": 89, "evaluations": 85870, "collision": true, "seconds": 0.0005580169963650405}
- {"width": 4, "trial": 90, "evaluations": 84449, "collision": true, "seconds": 0.0005281769845169038}
- {"width": 4, "trial": 91, "evaluations": 54809, "collision": true, "seconds": 0.000303402979625389}
- {"width": 4, "trial": 92, "evaluations": 102893, "collision": true, "seconds": 0.000623475993052125}
- {"width": 4, "trial": 93, "evaluations": 49548, "collision": true, "seconds": 0.00026855399482883513}
- {"width": 4, "trial": 94, "evaluations": 179972, "collision": true, "seconds": 0.001414651982486248}
- {"width": 4, "trial": 95, "evaluations": 21638, "collision": true, "seconds": 0.00011785500100813806}
- {"width": 4, "trial": 96, "evaluations": 97353, "collision": true, "seconds": 0.0005876620125491172}
- {"width": 4, "trial": 97, "evaluations": 132117, "collision": true, "seconds": 0.0008817040070425719}
- {"width": 4, "trial": 98, "evaluations": 158241, "collision": true, "seconds": 0.0011793849989771843}
- {"width": 4, "trial": 99, "evaluations": 39424, "collision": true, "seconds": 0.0002289700205437839}
- {"width": 4, "trial": 100, "evaluations": 57238, "collision": true, "seconds": 0.00032829699921421707}
- {"width": 4, "trial": 101, "evaluations": 29235, "collision": true, "seconds": 0.00016818000585772097}
- {"width": 4, "trial": 102, "evaluations": 98064, "collision": true, "seconds": 0.0005736490129493177}
- {"width": 4, "trial": 103, "evaluations": 67444, "collision": true, "seconds": 0.00037526400410570204}
- {"width": 4, "trial": 104, "evaluations": 34014, "collision": true, "seconds": 0.00019408998196013272}
- {"width": 4, "trial": 105, "evaluations": 63959, "collision": true, "seconds": 0.0003485189808998257}
- {"width": 4, "trial": 106, "evaluations": 56786, "collision": true, "seconds": 0.00029498699586838484}
- {"width": 4, "trial": 107, "evaluations": 81843, "collision": true, "seconds": 0.001845218997914344}
- {"width": 4, "trial": 108, "evaluations": 41006, "collision": true, "seconds": 0.0002491049817763269}
- {"width": 4, "trial": 109, "evaluations": 86405, "collision": true, "seconds": 0.0017182799929287285}
- {"width": 4, "trial": 110, "evaluations": 28616, "collision": true, "seconds": 0.0001656629901845008}
- {"width": 4, "trial": 111, "evaluations": 131525, "collision": true, "seconds": 0.0008616959967184812}
- {"width": 4, "trial": 112, "evaluations": 84155, "collision": true, "seconds": 0.001728553994325921}
- {"width": 4, "trial": 113, "evaluations": 95775, "collision": true, "seconds": 0.0005978629924356937}
- {"width": 4, "trial": 114, "evaluations": 51404, "collision": true, "seconds": 0.001528167020296678}
- {"width": 4, "trial": 115, "evaluations": 190087, "collision": true, "seconds": 0.002754232002189383}
- {"width": 4, "trial": 116, "evaluations": 46902, "collision": true, "seconds": 0.00029359300970099866}
- {"width": 4, "trial": 117, "evaluations": 74417, "collision": true, "seconds": 0.0016202509868890047}
- {"width": 4, "trial": 118, "evaluations": 34593, "collision": true, "seconds": 0.0002052689960692078}
- {"width": 4, "trial": 119, "evaluations": 52772, "collision": true, "seconds": 0.00029114901553839445}
- {"width": 4, "trial": 120, "evaluations": 141713, "collision": true, "seconds": 0.000946612999541685}
- {"width": 4, "trial": 121, "evaluations": 42541, "collision": true, "seconds": 0.00024191697593778372}
- {"width": 4, "trial": 122, "evaluations": 90467, "collision": true, "seconds": 0.0005265479849185795}
- {"width": 4, "trial": 123, "evaluations": 37644, "collision": true, "seconds": 0.00021079901489429176}
- {"width": 4, "trial": 124, "evaluations": 89724, "collision": true, "seconds": 0.0005020399985369295}
- {"width": 4, "trial": 125, "evaluations": 72321, "collision": true, "seconds": 0.00041609100298956037}
- {"width": 4, "trial": 126, "evaluations": 122703, "collision": true, "seconds": 0.0007663529831916094}
- {"width": 4, "trial": 127, "evaluations": 69278, "collision": true, "seconds": 0.00038899900391697884}
- {"width": 4, "trial": 128, "evaluations": 101578, "collision": true, "seconds": 0.0006031240045558661}
- {"width": 4, "trial": 129, "evaluations": 48953, "collision": true, "seconds": 0.0002640020102262497}
- {"width": 4, "trial": 130, "evaluations": 46754, "collision": true, "seconds": 0.00025668201851658523}
- {"width": 4, "trial": 131, "evaluations": 104587, "collision": true, "seconds": 0.0006164359801914543}
- {"width": 4, "trial": 132, "evaluations": 115366, "collision": true, "seconds": 0.0008943710126914084}
- {"width": 4, "trial": 133, "evaluations": 55526, "collision": true, "seconds": 0.0003030219813808799}
- {"width": 4, "trial": 134, "evaluations": 193739, "collision": true, "seconds": 0.0015007769980002195}
- {"width": 4, "trial": 135, "evaluations": 89433, "collision": true, "seconds": 0.0005150940269231796}
- {"width": 4, "trial": 136, "evaluations": 130617, "collision": true, "seconds": 0.0020995600207243115}
- {"width": 4, "trial": 137, "evaluations": 80371, "collision": true, "seconds": 0.00045904098078608513}
- {"width": 4, "trial": 138, "evaluations": 109655, "collision": true, "seconds": 0.001862700009951368}
- {"width": 4, "trial": 139, "evaluations": 30065, "collision": true, "seconds": 0.00017302099149674177}
- {"width": 4, "trial": 140, "evaluations": 41823, "collision": true, "seconds": 0.0002443020057398826}
- {"width": 4, "trial": 141, "evaluations": 115824, "collision": true, "seconds": 0.0007365420169662684}
- {"width": 4, "trial": 142, "evaluations": 116475, "collision": true, "seconds": 0.0007442709757015109}
- {"width": 4, "trial": 143, "evaluations": 68457, "collision": true, "seconds": 0.0003984389768447727}
- {"width": 4, "trial": 144, "evaluations": 71888, "collision": true, "seconds": 0.00039083597948774695}
- {"width": 4, "trial": 145, "evaluations": 120798, "collision": true, "seconds": 0.000757025001803413}
- {"width": 4, "trial": 146, "evaluations": 56261, "collision": true, "seconds": 0.0003027539933100343}
- {"width": 4, "trial": 147, "evaluations": 40139, "collision": true, "seconds": 0.0002336579782422632}
- {"width": 4, "trial": 148, "evaluations": 69036, "collision": true, "seconds": 0.0003853040107060224}
- {"width": 4, "trial": 149, "evaluations": 67420, "collision": true, "seconds": 0.0004053610027767718}
- {"width": 4, "trial": 150, "evaluations": 74237, "collision": true, "seconds": 0.0004219539987388998}
- {"width": 4, "trial": 151, "evaluations": 55712, "collision": true, "seconds": 0.0003262209938839078}
- {"width": 4, "trial": 152, "evaluations": 85577, "collision": true, "seconds": 0.00048628501826897264}
- {"width": 4, "trial": 153, "evaluations": 28746, "collision": true, "seconds": 0.00016825200873427093}
- {"width": 4, "trial": 154, "evaluations": 112874, "collision": true, "seconds": 0.0006773310014978051}
- {"width": 4, "trial": 155, "evaluations": 47425, "collision": true, "seconds": 0.00026480600354261696}
- {"width": 4, "trial": 156, "evaluations": 66791, "collision": true, "seconds": 0.00037346300086937845}
- {"width": 4, "trial": 157, "evaluations": 204988, "collision": true, "seconds": 0.0029141249833628535}
- {"width": 4, "trial": 158, "evaluations": 61741, "collision": true, "seconds": 0.0003687450080178678}
- {"width": 4, "trial": 159, "evaluations": 93368, "collision": true, "seconds": 0.0017918969970196486}
- {"width": 4, "trial": 160, "evaluations": 18590, "collision": true, "seconds": 0.00011563301086425781}
- {"width": 4, "trial": 161, "evaluations": 44975, "collision": true, "seconds": 0.00024846100131981075}
- {"width": 4, "trial": 162, "evaluations": 100918, "collision": true, "seconds": 0.0005970619968138635}
- {"width": 4, "trial": 163, "evaluations": 77356, "collision": true, "seconds": 0.0004368399968370795}
- {"width": 4, "trial": 164, "evaluations": 75702, "collision": true, "seconds": 0.0004417120071593672}
- {"width": 4, "trial": 165, "evaluations": 73830, "collision": true, "seconds": 0.000426076992880553}
- {"width": 4, "trial": 166, "evaluations": 58767, "collision": true, "seconds": 0.00033034500665962696}
- {"width": 4, "trial": 167, "evaluations": 118868, "collision": true, "seconds": 0.0007411740079987794}
- {"width": 4, "trial": 168, "evaluations": 24962, "collision": true, "seconds": 0.0001540950033813715}
- {"width": 4, "trial": 169, "evaluations": 155228, "collision": true, "seconds": 0.0010635789949446917}
- {"width": 4, "trial": 170, "evaluations": 75970, "collision": true, "seconds": 0.0018531300011090934}
- {"width": 4, "trial": 171, "evaluations": 19695, "collision": true, "seconds": 0.0001310480001848191}
- {"width": 4, "trial": 172, "evaluations": 49315, "collision": true, "seconds": 0.0015327089931815863}
- {"width": 4, "trial": 173, "evaluations": 101903, "collision": true, "seconds": 0.0006072790129110217}
- {"width": 4, "trial": 174, "evaluations": 136567, "collision": true, "seconds": 0.0009266060078516603}
- {"width": 4, "trial": 175, "evaluations": 16529, "collision": true, "seconds": 0.0001153250050265342}
- {"width": 4, "trial": 176, "evaluations": 68789, "collision": true, "seconds": 0.00038449798012152314}
- {"width": 4, "trial": 177, "evaluations": 121910, "collision": true, "seconds": 0.0007952140003908426}
- {"width": 4, "trial": 178, "evaluations": 63900, "collision": true, "seconds": 0.0003552909765858203}
- {"width": 4, "trial": 179, "evaluations": 47038, "collision": true, "seconds": 0.0002692309790290892}
- {"width": 4, "trial": 180, "evaluations": 112065, "collision": true, "seconds": 0.0006911320087965578}
- {"width": 4, "trial": 181, "evaluations": 114092, "collision": true, "seconds": 0.0006861939909867942}
- {"width": 4, "trial": 182, "evaluations": 62528, "collision": true, "seconds": 0.0003426280163694173}
- {"width": 4, "trial": 183, "evaluations": 87112, "collision": true, "seconds": 0.0004912730073556304}
- {"width": 4, "trial": 184, "evaluations": 40052, "collision": true, "seconds": 0.00023030198644846678}
- {"width": 4, "trial": 185, "evaluations": 53715, "collision": true, "seconds": 0.0003040409937966615}
- {"width": 4, "trial": 186, "evaluations": 211798, "collision": true, "seconds": 0.0017479030066169798}
- {"width": 4, "trial": 187, "evaluations": 70923, "collision": true, "seconds": 0.00039908700273372233}
- {"width": 4, "trial": 188, "evaluations": 83296, "collision": true, "seconds": 0.0004768679791595787}
- {"width": 4, "trial": 189, "evaluations": 95304, "collision": true, "seconds": 0.0005847539869137108}
- {"width": 4, "trial": 190, "evaluations": 70723, "collision": true, "seconds": 0.0003945270145777613}
- {"width": 4, "trial": 191, "evaluations": 103589, "collision": true, "seconds": 0.0006320430256891996}
- {"width": 4, "trial": 192, "evaluations": 116922, "collision": true, "seconds": 0.0007318989955820143}
- {"width": 4, "trial": 193, "evaluations": 115954, "collision": true, "seconds": 0.0007388470112346113}
- {"width": 4, "trial": 194, "evaluations": 64988, "collision": true, "seconds": 0.0003594130103010684}
- {"width": 4, "trial": 195, "evaluations": 90694, "collision": true, "seconds": 0.0005233059928286821}
- {"width": 4, "trial": 196, "evaluations": 97594, "collision": true, "seconds": 0.000582117005251348}
- {"width": 4, "trial": 197, "evaluations": 149489, "collision": true, "seconds": 0.0010366950009483844}
- {"width": 4, "trial": 198, "evaluations": 113662, "collision": true, "seconds": 0.0007336089911404997}
- {"width": 4, "trial": 199, "evaluations": 91276, "collision": true, "seconds": 0.0005479340034071356}
- {"width": 4, "trial": 200, "evaluations": 98675, "collision": true, "seconds": 0.00058338200324215}
- {"width": 4, "trial": 201, "evaluations": 92552, "collision": true, "seconds": 0.0019409399828873575}
- {"width": 4, "trial": 202, "evaluations": 35948, "collision": true, "seconds": 0.0002162120072171092}
- {"width": 4, "trial": 203, "evaluations": 78991, "collision": true, "seconds": 0.0016916309832595289}
- {"width": 4, "trial": 204, "evaluations": 75656, "collision": true, "seconds": 0.00042686497909016907}
- {"width": 4, "trial": 205, "evaluations": 211403, "collision": true, "seconds": 0.001781351020326838}
- {"width": 4, "trial": 206, "evaluations": 76404, "collision": true, "seconds": 0.00044927699491381645}
- {"width": 4, "trial": 207, "evaluations": 182588, "collision": true, "seconds": 0.0013774480030406266}
- {"width": 4, "trial": 208, "evaluations": 75991, "collision": true, "seconds": 0.0017482939874753356}
- {"width": 4, "trial": 209, "evaluations": 81445, "collision": true, "seconds": 0.0004933750024065375}
- {"width": 4, "trial": 210, "evaluations": 64088, "collision": true, "seconds": 0.0015675209870096296}
- {"width": 4, "trial": 211, "evaluations": 87941, "collision": true, "seconds": 0.0005228800000622869}
- {"width": 4, "trial": 212, "evaluations": 78441, "collision": true, "seconds": 0.00047702601295895875}
- {"width": 4, "trial": 213, "evaluations": 44511, "collision": true, "seconds": 0.00024870599736459553}
- {"width": 4, "trial": 214, "evaluations": 58134, "collision": true, "seconds": 0.000326537003275007}
- {"width": 4, "trial": 215, "evaluations": 57298, "collision": true, "seconds": 0.0003279570082668215}
- {"width": 4, "trial": 216, "evaluations": 98648, "collision": true, "seconds": 0.0005975379899609834}
- {"width": 4, "trial": 217, "evaluations": 38057, "collision": true, "seconds": 0.00021234399173408747}
- {"width": 4, "trial": 218, "evaluations": 106180, "collision": true, "seconds": 0.0006514569977298379}
- {"width": 4, "trial": 219, "evaluations": 50321, "collision": true, "seconds": 0.00046190101420506835}
- {"width": 4, "trial": 220, "evaluations": 47364, "collision": true, "seconds": 0.0002618790022097528}
- {"width": 4, "trial": 221, "evaluations": 121356, "collision": true, "seconds": 0.0007848870009183884}
- {"width": 4, "trial": 222, "evaluations": 15423, "collision": true, "seconds": 8.796699694357812e-05}
- {"width": 4, "trial": 223, "evaluations": 154410, "collision": true, "seconds": 0.001058677997207269}
- {"width": 4, "trial": 224, "evaluations": 101712, "collision": true, "seconds": 0.0006309949967544526}
- {"width": 4, "trial": 225, "evaluations": 36720, "collision": true, "seconds": 0.00020153800141997635}
- {"width": 4, "trial": 226, "evaluations": 20472, "collision": true, "seconds": 0.0001263029989786446}
- {"width": 4, "trial": 227, "evaluations": 46753, "collision": true, "seconds": 0.00028771901270374656}
- {"width": 4, "trial": 228, "evaluations": 130180, "collision": true, "seconds": 0.0008563110022805631}
- {"width": 4, "trial": 229, "evaluations": 130517, "collision": true, "seconds": 0.0008812419837340713}
- {"width": 4, "trial": 230, "evaluations": 44016, "collision": true, "seconds": 0.00025579598150216043}
- {"width": 4, "trial": 231, "evaluations": 62685, "collision": true, "seconds": 0.000347494991729036}
- {"width": 4, "trial": 232, "evaluations": 83217, "collision": true, "seconds": 0.0004769589868374169}
- {"width": 4, "trial": 233, "evaluations": 148162, "collision": true, "seconds": 0.0023520159884355962}
- {"width": 4, "trial": 234, "evaluations": 55479, "collision": true, "seconds": 0.00031160798971541226}
- {"width": 4, "trial": 235, "evaluations": 127857, "collision": true, "seconds": 0.0020538629905786365}
- {"width": 4, "trial": 236, "evaluations": 84511, "collision": true, "seconds": 0.0004857440071646124}
- {"width": 4, "trial": 237, "evaluations": 14220, "collision": true, "seconds": 8.415701449848711e-05}
- {"width": 4, "trial": 238, "evaluations": 62093, "collision": true, "seconds": 0.0003573710273485631}
- {"width": 4, "trial": 239, "evaluations": 151438, "collision": true, "seconds": 0.0010467289830558002}
- {"width": 4, "trial": 240, "evaluations": 46856, "collision": true, "seconds": 0.0015446399920620024}
- {"width": 4, "trial": 241, "evaluations": 130525, "collision": true, "seconds": 0.0008453619957435876}
- {"width": 4, "trial": 242, "evaluations": 59984, "collision": true, "seconds": 0.001553943002363667}
- {"width": 4, "trial": 243, "evaluations": 6485, "collision": true, "seconds": 4.189598257653415e-05}
- {"width": 4, "trial": 244, "evaluations": 186133, "collision": true, "seconds": 0.0014651649980805814}
- {"width": 4, "trial": 245, "evaluations": 47077, "collision": true, "seconds": 0.0002582519955467433}
- {"width": 4, "trial": 246, "evaluations": 24544, "collision": true, "seconds": 0.0001346520148217678}
- {"width": 4, "trial": 247, "evaluations": 114486, "collision": true, "seconds": 0.0006910999945830554}
- {"width": 4, "trial": 248, "evaluations": 134530, "collision": true, "seconds": 0.0008825919940136373}
- {"width": 4, "trial": 249, "evaluations": 117496, "collision": true, "seconds": 0.001981773995794356}
- {"width": 4, "trial": 250, "evaluations": 103847, "collision": true, "seconds": 0.0006522469921037555}
- {"width": 4, "trial": 251, "evaluations": 20653, "collision": true, "seconds": 0.0013375069829635322}
- {"width": 4, "trial": 252, "evaluations": 65907, "collision": true, "seconds": 0.00037107200478203595}
- {"width": 4, "trial": 253, "evaluations": 65190, "collision": true, "seconds": 0.0003533500130288303}
- {"width": 4, "trial": 254, "evaluations": 19762, "collision": true, "seconds": 0.0001190690090879798}
- {"width": 4, "trial": 255, "evaluations": 122627, "collision": true, "seconds": 0.0007592930051032454}
- {"width": 4, "trial": 256, "evaluations": 24609, "collision": true, "seconds": 0.0001536550116725266}
- {"width": 4, "limit": 262144, "counts": [67507, 58698, 125681, 84634, 74230, 104476, 75451, 82682, 42402, 218820, 127873, 26467, 34063, 50623, 56890, 64771, 54468, 169885, 50049, 109696, 83666, 102875, 87440, 39895, 83781, 68264, 99296, 56014, 87263, 61755, 104337, 26052, 26680, 110189, 244391, 63659, 95852, 20283, 140244, 11763, 27858, 141538, 46297, 34062, 76628, 86881, 105362, 122445, 120421, 142566, 49760, 67468, 94173, 101625, 39723, 135966, 119700, 51087, 186877, 115851, 50055, 82482, 117190, 66334, 43121, 62910, 64791, 65730, 123378, 153273, 45992, 95437, 79205, 16311, 39522, 44372, 13583, 73921, 99726, 70361, 103886, 55978, 92284, 25078, 33904, 27651, 68887, 51497, 85870, 84449, 54809, 102893, 49548, 179972, 21638, 97353, 132117, 158241, 39424, 57238, 29235, 98064, 67444, 34014, 63959, 56786, 81843, 41006, 86405, 28616, 131525, 84155, 95775, 51404, 190087, 46902, 74417, 34593, 52772, 141713, 42541, 90467, 37644, 89724, 72321, 122703, 69278, 101578, 48953, 46754, 104587, 115366, 55526, 193739, 89433, 130617, 80371, 109655, 30065, 41823, 115824, 116475, 68457, 71888, 120798, 56261, 40139, 69036, 67420, 74237, 55712, 85577, 28746, 112874, 47425, 66791, 204988, 61741, 93368, 18590, 44975, 100918, 77356, 75702, 73830, 58767, 118868, 24962, 155228, 75970, 19695, 49315, 101903, 136567, 16529, 68789, 121910, 63900, 47038, 112065, 114092, 62528, 87112, 40052, 53715, 211798, 70923, 83296, 95304, 70723, 103589, 116922, 115954, 64988, 90694, 97594, 149489, 113662, 91276, 98675, 92552, 35948, 78991, 75656, 211403, 76404, 182588, 75991, 81445, 64088, 87941, 78441, 44511, 58134, 57298, 98648, 38057, 106180, 50321, 47364, 121356, 15423, 154410, 101712, 36720, 20472, 46753, 130180, 130517, 44016, 62685, 83217, 148162, 55479, 127857, 84511, 14220, 62093, 151438, 46856, 130525, 59984, 6485, 186133, 47077, 24544, 114486, 134530, 117496, 103847, 20653, 65907, 65190, 19762, 122627, 24609], "seconds": 0.2162009350140579}
- {"width": 6, "trial": 1, "evaluations": 38169129, "collision": true, "seconds": 0.6199677429976873}
- {"width": 6, "trial": 2, "evaluations": 24093680, "collision": true, "seconds": 0.3309123200015165}
- {"width": 6, "trial": 3, "evaluations": 36948536, "collision": true, "seconds": 0.48919450797257014}
- {"width": 6, "trial": 4, "evaluations": 15959739, "collision": true, "seconds": 0.22806167200906202}
- {"width": 6, "trial": 5, "evaluations": 31815419, "collision": true, "seconds": 0.41691234198515303}
- {"width": 6, "trial": 6, "evaluations": 33836713, "collision": true, "seconds": 0.44734212799812667}
- {"width": 6, "trial": 7, "evaluations": 8050781, "collision": true, "seconds": 0.14339894501608796}
- {"width": 6, "trial": 8, "evaluations": 15286757, "collision": true, "seconds": 0.21914113499224186}
- {"width": 6, "trial": 9, "evaluations": 13473535, "collision": true, "seconds": 0.19771305500762537}
- {"width": 6, "trial": 10, "evaluations": 26747443, "collision": true, "seconds": 0.3467814849864226}
- {"width": 6, "trial": 11, "evaluations": 18447924, "collision": true, "seconds": 0.2568308300105855}
- {"width": 6, "trial": 12, "evaluations": 21717429, "collision": true, "seconds": 0.29382996101048775}
- {"width": 6, "limit": 67108864, "counts": [38169129, 24093680, 36948536, 15959739, 31815419, 33836713, 8050781, 15286757, 13473535, 26747443, 18447924, 21717429], "seconds": 4.011549160000868}
- {"width": 8, "trial": 1, "evaluations": 67108864, "collision": false, "seconds": 1.092279522010358}
- {"width": 8, "limit": 67108864, "counts": [null], "seconds": 1.0924556280078832}

Wall time 1491 s.
