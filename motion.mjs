// Track a selected patch in RGB thumbnails. No model weights or network calls.
export function track(frames, w, h, roi, search=10) {
  const [x0,y0,width,height]=roi;
  if (!frames.length || ![w,h,...roi,search].every(Number.isInteger) ||
      width<3 || height<3 || search<1 || x0<0 || x0+width>w || y0<0 || y0+height>h)
    throw Error("Check patch bounds and dimensions");
  const size=width*height, tpl=new Float32Array(size);
  let x=x0,y=y0,mean=0,power=0;
  const result=[];
  for (const {rgb,t} of frames) {
    if (rgb.length!==w*h*3 || !Number.isFinite(t) || (result.length && t<=result.at(-1).t))
      throw Error("Bad RGB frame or timestamp");
    const luma=new Float32Array(w*h);
    for(let i=0;i<luma.length;i++) luma[i]=.213*rgb[3*i]+.715*rgb[3*i+1]+.072*rgb[3*i+2];
    if (!result.length) {
      for(let j=0;j<size;j++) mean+=(tpl[j]=luma[(y+Math.floor(j/width))*w+x+j%width]);
      mean/=size;
      for(let j=0;j<size;j++) {tpl[j]-=mean;power+=tpl[j]**2;}
      if (power<size*4) throw Error("Choose a more distinctive patch");
    }
    let best=-2,bx=x,by=y;
    for(let v=Math.max(0,y-search);v<=Math.min(h-height,y+search);v++){
      for(let u=Math.max(0,x-search);u<=Math.min(w-width,x+search);u++){
        let sum=0,sq=0,cross=0,k=0;
        for(let r=0;r<height;r++)for(let c=0;c<width;c++){
          const p=luma[(v+r)*w+u+c]; sum+=p; sq+=p*p; cross+=p*tpl[k++];
        }
        const score=cross/Math.sqrt(power*Math.max(.001,sq-sum*sum/size));
        if(score>best){best=score;bx=u;by=v;}
      }
    }
    const valid=best>=.72;
    if(valid){x=bx;y=by;}
    result.push({t,x:valid?x+width/2:null,y:valid?y+height/2:null,correlation:+best.toFixed(3)});
  }
  return result;
}
