#!/bin/zsh
# jobs.sh <timing|quality|auto>: the queued measurements. Leaves <name>.log and <name>.done in tmp.
cd "${0:A:h}/../.."; T="$LAB/tmp/bakeoff/frustum-rate/tmp"; rm -f "$T/$1.done"
A='"whole":{"cuts":[]},"c1_4.8":{"cuts":[1,4.8]},"c2.9_10.5":{"cuts":[2.9,10.5]}'
M=$A',"c2.9":{"cuts":[2.9]},"c1_2.9_8":{"cuts":[1,2.9,8]},"c1_4.8_s2":{"cuts":[1,4.8],"step":[1,1.5,2]}'
case $1 in
timing) export GPU_EXCLUSIVE=1; J=(rate.js '{"view":"sun","phases":0,"arms":{'$M'}}' '{"view":"disc60","phases":0,"arms":{'$M'}}' '{"view":"arm","phases":0,"arms":{'$M'}}' '{"view":"close","phases":0,"arms":{'$M'}}') ;;
quality) J=(rate.js '{"view":"sun","reps":1,"arms":{'$A'}}' '{"view":"disc60","reps":1,"arms":{'$A'}}' '{"view":"arm","reps":1,"arms":{'$A'}}' '{"view":"sun","survey":"twomass","reps":1,"arms":{'$A'}}') ;;
curve) export GPU_EXCLUSIVE=1; J=(rate.js '{"view":"arm","tag":"curve","phases":8}' '{"view":"sun","survey":"twomass","tag":"curve","phases":8}') ;;
steps) export GPU_EXCLUSIVE=1 FR_STEPS=layers; J=(steps.js '{"view":"sun"}' '{"view":"disc60"}' '{"view":"arm"}') ;;
kernels) export GPU_EXCLUSIVE=1; J=(kernels.js '{"view":"sun"}' '{"view":"disc60"}' '{"view":"arm"}') ;;
map) export GPU_EXCLUSIVE=1; J=(auto.js '{"view":"arm","tag":"map","aims":[0,0.02],"frames":45,"phases":8,"save":[44]}' '{"view":"sun","tag":"map","aims":[0,0.02,0.05],"frames":45,"phases":8,"save":[44]}' '{"view":"disc60","tag":"map","aims":[0,0.02,0.05],"frames":45,"phases":8,"save":[44]}' '{"view":"sun","survey":"twomass","tag":"map","aims":[0,0.02],"frames":45,"phases":8,"save":[44]}') ;;
last) export GPU_EXCLUSIVE=1; F='"tag":"first","phases":1'; J=(auto.js '{"view":"sun","tag":"end","end":true,"truth":"sun_curve","aims":[0,0.02],"frames":45,"phases":8,"save":[44],"clip":[1000,300,900,560]}' '{"view":"arm","tag":"end","end":true,"truth":"arm_place","aims":[0,0.02],"frames":45,"phases":8,"save":[44],"clip":[1000,600,900,560]}' '{"script":"rate.js","view":"arm","truth":"arm_place",'$F'}' '{"script":"rate.js","view":"sun","truth":"sun_curve",'$F'}' '{"script":"rate.js","view":"disc60","truth":"disc60_curve",'$F'}') ;;
walk) export GPU_EXCLUSIVE=1; J=(rate.js '{"view":"arm","tag":"walk","truth":"arm_place","phases":8}' '{"view":"sun","tag":"walk","truth":"sun_curve","phases":8}' '{"view":"disc60","tag":"walk","truth":"disc60_curve","phases":8}' '{"view":"sun","survey":"twomass","tag":"walk","truth":"sun_twomass_place","phases":8}') ;;
rot) J=(rate.js '{"view":"arm","tag":"rot","reps":1,"phases":16,"arms":{"expo":{"cuts":[],"share":1,"gain":0,"scale":0.5},"whole":{"cuts":[],"filter":0.06,"scale":0.5},"still":{"cuts":[1,4.8],"filter":0.06,"scale":0.5},"turning":{"cuts":[1,4.8],"filter":0.06,"scale":0.5,"rotate":true}}}') ;;
place) export GPU_EXCLUSIVE=1; J=(rate.js '{"view":"arm","tag":"place","fine":true,"phases":8}' '{"view":"sun","survey":"twomass","tag":"place","fine":true,"phases":8}') ;;
star) export GPU_EXCLUSIVE=1; J=(rate.js '{"view":"sun","tag":"star","phases":8}' '{"view":"disc60","tag":"star","phases":8}') ;;
filter) export GPU_EXCLUSIVE=1; J=(rate.js '{"view":"sun","phases":0,"arms":{'$A'}}' '{"view":"disc60","phases":0,"arms":{'$A'}}') ;;
auto) export GPU_EXCLUSIVE=1; J=(auto.js '{"view":"arm","aims":[0,0.05,0.02],"frames":50,"save":[0,1,30,46,47,48,49]}' '{"view":"sun","aims":[0,0.05],"frames":50,"save":[0,1,30,46,47,48,49]}' '{"view":"arm","tag":"turn","turn":1.5,"aims":[0,0.05],"frames":24,"save":[21,22,23]}' '{"view":"sun","survey":"twomass","aims":[0,0.05],"frames":40,"save":[0,38,39]}') ;;
check) C='"whole":{"cuts":[]},"whole2":{"cuts":[],"offset":64}'; J=(rate.js '{"view":"sun","tag":"fine","reps":1,"phases":8,"scale":0.25,"arms":{'$C'}}' '{"view":"arm","tag":"fine","reps":1,"phases":8,"scale":0.25,"arms":{'$C'}}') ;;
esac
zsh tools/frustum-rate/run.sh $J > "$T/$1.log" 2>&1; echo $? > "$T/$1.done"
