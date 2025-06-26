import { Canvas } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";

import Model from "../../3d_models/Logo";


export default function LogoModel() {
    return (
        <Canvas>
            <ambientLight intensity={.5}/>
            <pointLight position={[0.0, 0.0, 1.5]} intensity={5.0} color="#988cfd"/>
            <OrbitControls
                enableZoom={false}
                enableRotate={false}
                enablePan={false}
                enableDamping={false}
            />
            <Model/>
        </Canvas>
    );
}
