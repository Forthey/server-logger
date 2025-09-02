import React, { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import { useGLTF } from '@react-three/drei'


function Model(props) {
  const { nodes, materials } = useGLTF('/logo.glb');

  const ref = useRef();

  let time = 0;

  useFrame(() => {
    if (ref.current) {
      ref.current.rotation.y = Math.sin(time) / 4;
      
      time = (time + 0.005) % (2 * Math.PI);
    }
  });

  return (
    <group {...props} dispose={null} scale={.64} ref={ref}>
      <mesh geometry={nodes.Cube.geometry} material={materials.Material} rotation={[0, Math.PI / 2, 0]} scale={[0.718, 3.345, 3.345]} />
      <mesh geometry={nodes.Text002.geometry} material={materials['Material.002']} position={[-2.71, -0.49, 0.011]} rotation={[Math.PI / 2, 0, 0]} scale={[4.073, 3.456, 4.073]} />
      <mesh geometry={nodes.Text.geometry} material={materials.Material} position={[-2.422, -1.291, 0.012]} rotation={[Math.PI / 2, 0, 0]} scale={[0.956, 1.087, 0.956]} />
    </group>
  )
}


useGLTF.preload('/logo.glb')


export default React.memo(Model);
