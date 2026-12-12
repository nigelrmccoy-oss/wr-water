import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const modelCache = new Map();

export function loadModel(name) {
    if (modelCache.has(name)) {
        return modelCache.get(name);
    }

    const loader = new GLTFLoader();
    const promise = loader.load(`data/models/${name}.glb`)
        .then((gltf) => {
            console.log(`Loaded model: ${name}`);
            return gltf.scene;
        })
        .catch((error) => {
            console.warn(`Failed to load model: ${name}`, error);
            return null;
        });

    modelCache.set(name, promise);
    return promise;
}

export function cloneModel(scene, childName) {
    if (childName) {
        const child = scene.getObjectByName(childName);
        if (!child) {
            console.warn(`Child not found: ${childName}`);
            return null;
        }
        return child.clone(true);
    }
    return scene.clone(true);
}

export function fitToBox(obj, w, h, d) {
    const box = new THREE.Box3().setFromObject(obj);
    const size = box.getSize(new THREE.Vector3());
    const scale = Math.max(w / size.x, d / size.z);
    obj.scale.set(scale, scale, scale);

    const center = box.getCenter(new THREE.Vector3());
    obj.position.y = -center.y;
    obj.position.x = -center.x;
    obj.position.z = -center.z;

    return obj;
}
