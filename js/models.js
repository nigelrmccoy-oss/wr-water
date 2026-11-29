import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Box3, Vector3 } from 'three';

const MODEL_PATH = 'data/models/';
const MODELS = {
  well_house: null,
  water_treatment_plant: null,
  asr_site: null,
  reservoir: null,
  water_tower: null
};

export const loadModels = async () => {
  const loader = new GLTFLoader();
  const promises = [];

  for (const [name, path] of Object.entries({
    well_house: 'well_house.glb',
    water_treatment_plant: 'water_treatment_plant.glb',
    asr_site: 'asr_site.glb',
    reservoir: 'reservoir.glb',
    water_tower: 'water_tower.glb'
  })) {
    promises.push(
      loader.loadAsync(MODEL_PATH + path)
        .then(gltf => {
          MODELS[name] = gltf.scene;
          return name;
        })
        .catch(err => {
          console.warn(`Failed to load model ${name}:`, err.message);
          return null;
        })
    );
  }

  await Promise.all(promises);
};

export const getModel = (kind, type) => {
  if (kind === 'well' || kind === 'wtp') return MODELS.well_house;
  if (kind === 'surface') return MODELS.water_treatment_plant;
  if (kind === 'asr') return MODELS.asr_site;
  if (type === 'reservoir') return MODELS.reservoir;
  if (type === 'tower' || type === 'elevated') return MODELS.water_tower;
  return null;
};

export const createModelInstance = (model, scaleToBox, yOffset = 0) => {
  if (!model) return null;

  const instance = model.clone(true);
  const box = new Box3().setFromObject(instance);
  const size = box.getSize(new Vector3());
  const scale = Math.max(scaleToBox.x / size.x, scaleToBox.y / size.y, scaleToBox.z / size.z);

  instance.scale.set(scale, scale, scale);
  instance.position.y = yOffset;

  return instance;
};

export const getStorageNode = (model, nodeName) => {
  if (!model) return null;
  const node = model.getObjectByName(nodeName);
  return node ? node.clone(true) : null;
};
