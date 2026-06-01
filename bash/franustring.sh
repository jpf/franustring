#!/usr/bin/env bash
n=$1;s=;while ((${#s}<n));do p=$((${#s}+1));if (((p+1)%10==0));then s+="($((p+1)))";else s+=$((p%10));fi;done;echo "${s:0:n}"
