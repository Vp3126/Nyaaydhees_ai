import { useRef, useState } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { useTexture, Float, PerspectiveCamera, Environment } from '@react-three/drei';
import * as THREE from 'three';

function ImagePlane() {
    // Load the texture
    const texture = useTexture('/hero-scales.png');
    const meshRef = useRef<THREE.Mesh>(null);

    // State for mouse interaction
    const [hovered, setHover] = useState(false);

    useFrame((state) => {
        if (!meshRef.current) return;

        // Smooth floating animation is handled by <Float>, 
        // we add mouse tilt here
        const { x, y } = state.pointer;

        // Smoothly interpolate rotation based on mouse position
        meshRef.current.rotation.x = THREE.MathUtils.lerp(
            meshRef.current.rotation.x,
            -y * 0.05, // Tilt up/down
            0.1
        );
        meshRef.current.rotation.y = THREE.MathUtils.lerp(
            meshRef.current.rotation.y,
            x * 0.05, // Tilt left/right
            0.1
        );
    });

    return (
        <Float speed={1} rotationIntensity={0.02} floatIntensity={0.05}>
            <mesh
                ref={meshRef}
                position={[0, 1.0, 0]} // Shift image up further
                scale={[4.5, 3.5, 1]} // Aspect ratio adjustment
                onPointerOver={() => setHover(true)}
                onPointerOut={() => setHover(false)}
            >
                <planeGeometry args={[1, 1]} />
                <meshStandardMaterial
                    map={texture}
                    transparent={true}
                    side={THREE.DoubleSide}
                    roughness={0.4}
                    metalness={0.1}
                />
            </mesh>
        </Float>
    );
}

export const Hero3D = () => {
    return (
        <div className="w-full h-full min-h-[500px]">
            <Canvas>
                <PerspectiveCamera makeDefault position={[0, 0, 6]} />
                <ambientLight intensity={1.5} />
                <pointLight position={[10, 10, 10]} intensity={1} />
                <spotLight position={[-10, 10, 10]} angle={0.3} penumbra={1} intensity={1} />

                <ImagePlane />

                {/* Environment for better reflections if metalness is used */}
                <Environment preset="city" />
            </Canvas>
        </div>
    );
};
