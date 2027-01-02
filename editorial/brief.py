from mix import mix
lines=[(0,75,'A zipper in eighteen fifty-one?'),(77,135,'Only on paper.'),(149,207,'Elias Howe patented the idea.'),(209,244,'He never built it.'),(246,299,"Then came Judson’s clasp.")]
notes=[(i*7.5,[38,45,41,43,38][i//8]+[0,19,24,15,7,24,22,19][i%8],.27*(-1)**i) for i in range(40)]
mix(lines,300,notes,[(10,.22,89,.16),*[(i,.039,1550,.063) for i in range(16,34)],*[(i,.19,185,.081) for i in range(84,129,8)],(135,.25,84,.16),(208,.18,170,.12),(254,.25,101,.13)])
