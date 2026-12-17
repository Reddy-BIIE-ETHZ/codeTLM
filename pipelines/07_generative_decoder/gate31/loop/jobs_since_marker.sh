#!/bin/bash
# prints the job ids of round $1 submitted after the last line of loop_jobs.log that contains the word "resubmitting"
cd /path/to/codetlm_root/gate31
awk '/resubmitting/{n=0} {a[n++]=$0} END{for(i=0;i<n;i++)print a[i]}' loop_jobs.log | grep -E "_r$1 |_r$1_" | awk '{print $3}' | paste -sd, -
