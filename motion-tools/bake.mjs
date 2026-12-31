import {Bone, PerspectiveCamera, Vector3} from 'three'
import gsapPackage from 'gsap'
import {Body, Plane, Sphere, World, Vec3} from 'cannon-es'
import {readFileSync,writeFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'

const gsap = gsapPackage.gsap
export function bake(spec) {
  const {frames, ease = 'sine.inOut', bones = [], camera, drop} = spec
  if (!Number.isInteger(frames) || frames < 2) throw Error('Invalid frame count')
  const progress = gsap.parseEase(ease)
  if (!progress) throw Error('Unknown GSAP ease')
  const rig = new Map()
  for (const part of bones) {
    if (!part.id || rig.has(part.id)) throw Error('Duplicate or missing bone')
    const joint = new Bone()
    joint.position.fromArray(part.offset)
    if (part.parent) {
      const parent = rig.get(part.parent)
      if (!parent) throw Error('List parents before children')
      parent.add(joint)
    }
    rig.set(part.id,joint)
  }
  const lens = camera && new PerspectiveCamera(camera.fov, camera.aspect, .01, 10000)
  const world = new World({gravity:new Vec3(0,-9.81,0)})
  let body
  if (drop) {
    const floor = new Body({mass:0,shape:new Plane()})
    floor.quaternion.setFromEuler(-Math.PI/2,0,0)
    body = new Body({mass:1,shape:new Sphere(drop.radius),position:new Vec3(...drop.position)})
    world.defaultContactMaterial.restitution = drop.restitution ?? .25
    world.addBody(floor)
    world.addBody(body)
  }
  const samples = [], poses = []
  for (let i=0; i<frames; i++) {
    const t = i/(frames-1), u = progress(t)
    samples.push([t,u])
    if (lens) {
      lens.position.fromArray(camera.from).lerp(new Vector3(...camera.to),u)
      lens.lookAt(...camera.target)
      lens.updateMatrixWorld()
    }
    const joints = {}
    for (const part of bones) {
      const bone = rig.get(part.id)
      bone.rotation.z = (part.start + u*(part.end-part.start))*Math.PI/180
      const point = bone.getWorldPosition(new Vector3())
      joints[part.id] = {world:point.toArray()}
      if (lens) joints[part.id].ndc = point.project(lens).toArray()
    }
    if (body && i) for (let step=0;step<4;step++) world.step(1/120)
    poses.push({joints,body:body?.position.toArray()})
  }
  return {fps:30,position_curve:{source:'GSAP '+ease,samples},poses}
}
if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  const spec=JSON.parse(readFileSync(process.argv[2],'utf8'))
  writeFileSync(process.argv[3],JSON.stringify(bake(spec)))
}
