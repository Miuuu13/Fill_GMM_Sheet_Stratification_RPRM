this is the link to my file /home/manuela/Projects/PROJECT_FromCoords2FearNeuroTrace/all_freezing_events_csv_0_7_20251008.csv

reminder of the structure (and column names)
Note: only animal_id_batch/animal_key so digit_capitalletter tell a unique animal as 955_A and 955_F can exists! filter correctly!
idx,animal_id,batch,session,rp,freezing_start_frame,freezing_end_frame,freezing_start_sec,freezing_end_sec,freezing_duration_sec
1,1002,B,s1,rp,4002,4069,160.08,162.76,2.68
2,1002,B,s1,rp,17910,17992,716.4,719.68,3.28
1,1002,B,s10,rp,6417,6480,256.68,259.2,2.52
2,1002,B,s10,rp,13633,13730,545.32,549.2,3.88
3,1002,B,s10,rp,14074,14141,562.96,565.64,2.68
1,1002,B,s2,rp,280,332,11.2,13.28,2.08
2,1002,B,s2,rp,482,543,19.28,21.72,2.44
3,1002,B,s2,rp,1030,1111,41.2,44.44,3.24
4,1002,B,s2,rp,1903,1956,76.12,78.24,2.12
.....
58,1012,B,s9,rm,37337,37586,1493.48,1503.44,9.96
59,1012,B,s9,rm,38144,38413,1525.76,1536.52,10.76
60,1012,B,s9,rm,39079,39129,1563.16,1565.16,2.0
61,1012,B,s9,rm,39860,39956,1594.4,1598.24,3.84
1,1020,C,s1,rm,26753,26804,1070.12,1072.16,2.04
2,1020,C,s1,rm,26866,26916,1074.64,1076.64,2.0
1,1020,C,s10,rm,3850,3944,154.0,157.76,3.76
2,1020,C,s10,rm,16683,16765,667.32,670.6,3.28
3,1020,C,s10,rm,19371,19423,774.84,776.92,2.08
1,1020,C,s2,rm,147,241,5.88,9.64,3.76
2,1020,C,s2,rm,283,353,11.32,14.12,2.8
3,1020,C,s2,rm,376,525,15.04,21.0,5.96
4,1020,C,s2,rm,612,745,24.48,29.8,5.32
5,1020,C,s2,rm,909,982,36.36,39.28,2.92
6,1020,C,s2,rm,1075,1190,43.0,47.6,4.6
7,1020,C,s2,rm,1260,1325,50.4,53.0,2.6

Note it can happen that a session for an animal is missing, then you have to fill the table with NaN

i want to use /home/manuela/Projects/PROJECT_FromCoords2FearNeuroTrace/gmm_empty.csv
file and create a data frame to fill

later i want the filled file to be saved as gmm_filled.csv in the cwd

i tell you now how to use the columns

Animal, do not use 

animal_key, use this for filtering the freezing events for this animal by looking at the animal_id,batch,session animal_ key = animal_id + batch  1002_B for example 

wrtite a helper to calculate freezing %, or helpers use only the time that is exactly in the timme window, eg if it is from 180 sec to 210 seconds, then use the freeings that are inside, but if a freezing overlaps for only 1.02 sec then just use the 1.02 s overlap with the time window (so use it but just the overlapping sec) freezing_time/time_windw_time gives freezing %?

#freezing % in s1
Freezing_Hb_C2_Hb, first 180 sec of s1 -> use a function called get_hab_freezing  to get the freezing % of all sessions s1 for all animals 

we start with the first columns of the habituation sessions and how to fill them (ed come later, they have a different tone structure)

_1 at the end marks the first tone 7.4... is the CSM tone 12.4 is the CSP tone 
they are alternating so the structure is (start after habituation time of 180s)
to  get the time windows for 7.4kHz_=CSM tone
and 12.4kHz = CSP tone 
CSM windows: [(180, 210), (360, 390), (540, 570), (720, 750), (900, 930)]
CSP windows: [(270, 300), (450, 480), (630, 660), (810, 840), (990, 1020)]

#freezing % in s2
Freezing_Hb_C3_Hb,  same as for 12, but replace in function session by s2 tones CSM and CSP have same windows!
Freezing_Hb_C3_7.4kHz_1,
Freezing_Hb_C3_7.4kHz_2,
Freezing_Hb_C3_7.4kHz_3,
Freezing_Hb_C3_7.4kHz_4,
Freezing_Hb_C3_7.4kHz_5,
Freezing_Hb_C3_12.4kHz_1,
Freezing_Hb_C3_12.4kHz_2,
Freezing_Hb_C3_12.4kHz_3,
Freezing_Hb_C3_12.4kHz_4,
Freezing_Hb_C3_12.4kHz_5,


