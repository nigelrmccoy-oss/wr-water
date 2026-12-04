/** @fileoverview Procedural 3D model of a water treatment plant */
import * as THREE from 'three';

/** @returns {THREE.Group} */
export function buildWaterTreatmentPlant() {
  const root = new THREE.Group();
  root.name = 'water_treatment_plant';

  // Materials (shared across the plant)
  const concrete = new THREE.MeshStandardMaterial({ color: 0x888888, roughness: 0.7 });
  const steel = new THREE.MeshStandardMaterial({ color: 0xaaaaaa, metalness: 0.8, roughness: 0.3 });
  const brick = new THREE.MeshStandardMaterial({ color: 0xc67c4e, roughness: 0.6 });
  const water = new THREE.MeshStandardMaterial({ color: 0x4a90e2, roughness: 0.1, metalness: 0.1 });
  const glass = new THREE.MeshStandardMaterial({ color: 0x666666, roughness: 0.2, metalness: 0.3, transparent: true, opacity: 0.3 });

  // Create all plant components
  const headworks = createHeadworks();
  const rapidMix = createRapidMix();
  const flocculation = createFlocculation();
  const sedimentation = createSedimentation();
  const filterBuilding = createFilterBuilding();
  const ozoneBuilding = createOzoneBuilding();
  const uvBuilding = createUVBuilding();
  const clearwell = createClearwell();
  const highLift = createHighLift();
  const chemicalBuilding = createChemicalBuilding();
  const adminBuilding = createAdminBuilding();
  const roads = createRoads();
  const fence = createFence();

  // Add all components to the root
  root.add(headworks, rapidMix, flocculation, sedimentation, filterBuilding,
           ozoneBuilding, uvBuilding, clearwell, highLift, chemicalBuilding,
           adminBuilding, roads, fence);

  return root;
}

/**
 * River intake structure with screens and low-lift pumps
 * @returns {THREE.Group}
 */
function createHeadworks() {
  const group = new THREE.Group();
  group.name = 'headworks';

  // Intake structure (ESTIMATE: 15m wide, 10m long, 5m tall)
  const structure = new THREE.Mesh(
    new THREE.BoxGeometry(15, 5, 10),
    concrete
  );
  structure.position.y = 2.5;
  group.add(structure);

  // Screens (ESTIMATE: 3 screens, 12m wide, 3m tall)
  for (let i = 0; i < 3; i++) {
    const screen = new THREE.Mesh(
      new THREE.BoxGeometry(12, 0.2, 3),
      steel
    );
    screen.position.set(-4 + i * 5, 1.5, 0);
    group.add(screen);
  }

  // Low-lift pump house (ESTIMATE: 8m x 6m x 4m)
  const pumpHouse = new THREE.Mesh(
    new THREE.BoxGeometry(8, 4, 6),
    brick
  );
  pumpHouse.position.set(0, 2, -10);
  group.add(pumpHouse);

  return group;
}

/**
 * Rapid-mix tanks
 * @returns {THREE.Group}
 */
function createRapidMix() {
  const group = new THREE.Group();
  group.name = 'rapid_mix';

  // 4 tanks (ESTIMATE: 6m diameter, 4m tall)
  for (let i = 0; i < 4; i++) {
    const tank = new THREE.Mesh(
      new THREE.CylinderGeometry(3, 3, 4, 16),
      concrete
    );
    tank.position.set(-6 + i * 8, 2, 0);
    tank.rotation.x = Math.PI / 2;
    group.add(tank);

    // Water level
    const waterLevel = new THREE.Mesh(
      new THREE.CylinderGeometry(2.9, 2.9, 0.2, 16),
      water
    );
    waterLevel.position.set(-6 + i * 8, 3.5, 0);
    waterLevel.rotation.x = Math.PI / 2;
    group.add(waterLevel);
  }

  return group;
}

/**
 * Flocculation tanks
 * @returns {THREE.Group}
 */
function createFlocculation() {
  const group = new THREE.Group();
  group.name = 'flocculation';

  // 4 rectangular tanks (ESTIMATE: 12m x 4m x 3m)
  for (let i = 0; i < 4; i++) {
    const tank = new THREE.Mesh(
      new THREE.BoxGeometry(12, 3, 4),
      concrete
    );
    tank.position.set(-8 + i * 14, 1.5, 0);
    group.add(tank);

    // Paddles (ESTIMATE: 2 per tank)
    for (let j = 0; j < 2; j++) {
      const paddle = new THREE.Mesh(
        new THREE.BoxGeometry(10, 0.3, 0.5),
        steel
      );
      paddle.position.set(-5 + j * 8, 2, 0);
      paddle.rotation.y = Math.PI / 4;
      group.add(paddle);
    }
  }

  return group;
}

/**
 * Sedimentation basins
 * @returns {THREE.Group}
 */
function createSedimentation() {
  const group = new THREE.Group();
  group.name = 'sedimentation';

  // 4 basins (ESTIMATE: 60m x 15m x 3m)
  for (let i = 0; i < 4; i++) {
    const basin = new THREE.Mesh(
      new THREE.BoxGeometry(60, 3, 15),
      concrete
    );
    basin.position.set(-120 + i * 130, 1.5, 0);
    group.add(basin);

    // Dividers (ESTIMATE: 3 dividers per basin)
    for (let j = 1; j < 3; j++) {
      const divider = new THREE.Mesh(
        new THREE.BoxGeometry(60, 0.2, 0.5),
        concrete
      );
      divider.position.set(-120 + i * 130, 1.5, -7 + j * 7);
      group.add(divider);
    }
  }

  return group;
}

/**
 * Filter building with 8 filter cells
 * @returns {THREE.Group}
 */
function createFilterBuilding() {
  const group = new THREE.Group();
  group.name = 'filter_building';

  // Building structure (ESTIMATE: 40m x 20m x 8m)
  const building = new THREE.Mesh(
    new THREE.BoxGeometry(40, 8, 20),
    brick
  );
  building.position.y = 4;
  group.add(building);

  // Roof
  const roof = new THREE.Mesh(
    new THREE.BoxGeometry(42, 2, 22),
    steel
  );
  roof.position.set(0, 8, 0);
  group.add(roof);

  // 8 filter cells (ESTIMATE: 4m x 4m x 3m each)
  for (let i = 0; i < 4; i++) {
    for (let j = 0; j < 2; j++) {
      const filter = new THREE.Mesh(
        new THREE.BoxGeometry(4, 3, 4),
        concrete
      );
      filter.position.set(-18 + i * 10, 1.5, -8 + j * 10);
      group.add(filter);

      // Filter media (ESTIMATE: 3m diameter, 2.5m tall)
      const media = new THREE.Mesh(
        new THREE.CylinderGeometry(1.5, 1.5, 2.5, 16),
        water
      );
      media.position.set(-18 + i * 10, 0.25, -8 + j * 10);
      group.add(media);
    }
  }

  return group;
}

/**
 * Ozone building
 * @returns {THREE.Group}
 */
function createOzoneBuilding() {
  const group = new THREE.Group();
  group.name = 'ozone_building';

  // Building (ESTIMATE: 15m x 10m x 6m)
  const building = new THREE.Mesh(
    new THREE.BoxGeometry(15, 6, 10),
    brick
  );
  building.position.y = 3;
  group.add(building);

  // Ozone generators (ESTIMATE: 3 units)
  for (let i = 0; i < 3; i++) {
    const generator = new THREE.Mesh(
      new THREE.BoxGeometry(2, 1.5, 2),
      steel
    );
    generator.position.set(-4 + i * 6, 1, 0);
    group.add(generator);
  }

  return group;
}

/**
 * UV building
 * @returns {THREE.Group}
 */
function createUVBuilding() {
  const group = new THREE.Group();
  group.name = 'uv_building';

  // Building (ESTIMATE: 12m x 8m x 5m)
  const building = new THREE.Mesh(
    new THREE.BoxGeometry(12, 5, 8),
    brick
  );
  building.position.y = 2.5;
  group.add(building);

  // UV lamps (ESTIMATE: 4 banks)
  for (let i = 0; i < 4; i++) {
    const lampBank = new THREE.Mesh(
      new THREE.BoxGeometry(10, 0.5, 1),
      glass
    );
    lampBank.position.set(-4 + i * 4, 2, 0);
    group.add(lampBank);
  }

  return group;
}

/**
 * Clearwell (buried reservoir)
 * @returns {THREE.Group}
 */
function createClearwell() {
  const group = new THREE.Group();
  group.name = 'clearwell';

  // Underground tank (ESTIMATE: 30m x 20m x 6m, buried 2m)
  const tank = new THREE.Mesh(
    new THREE.BoxGeometry(30, 6, 20),
    concrete
  );
  tank.position.y = -1;
  group.add(tank);

  // Access hatch
  const hatch = new THREE.Mesh(
    new THREE.BoxGeometry(3, 0.5, 3),
    steel
  );
  hatch.position.set(0, 0, 0);
  group.add(hatch);

  return group;
}

/**
 * High-lift pumping station
 * @returns {THREE.Group}
 */
function createHighLift() {
  const group = new THREE.Group();
  group.name = 'high_lift';

  // Pump house (ESTIMATE: 10m x 8m x 6m)
  const house = new THREE.Mesh(
    new THREE.BoxGeometry(10, 6, 8),
    brick
  );
  house.position.y = 3;
  group.add(house);

  // Pumps (ESTIMATE: 4 large pumps)
  for (let i = 0; i < 4; i++) {
    const pump = new THREE.Mesh(
      new THREE.CylinderGeometry(1, 1, 2, 16),
      steel
    );
    pump.position.set(-3 + i * 4, 1, 0);
    pump.rotation.x = Math.PI / 2;
    group.add(pump);

    // Motor
    const motor = new THREE.Mesh(
      new THREE.BoxGeometry(1.5, 1, 1.5),
      steel
    );
    motor.position.set(-3 + i * 4, 2, 0);
    group.add(motor);
  }

  return group;
}

/**
 * Chemical building with storage tanks
 * @returns {THREE.Group}
 */
function createChemicalBuilding() {
  const group = new THREE.Group();
  group.name = 'chemical_building';

  // Building (ESTIMATE: 12m x 10m x 5m)
  const building = new THREE.Mesh(
    new THREE.BoxGeometry(12, 5, 10),
    brick
  );
  building.position.y = 2.5;
  group.add(building);

  // Chemical tanks (ESTIMATE: 3 tanks, 4m diameter, 8m tall)
  for (let i = 0; i < 3; i++) {
    const tank = new THREE.Mesh(
      new THREE.CylinderGeometry(2, 2, 8, 16),
      steel
    );
    tank.position.set(-4 + i * 6, 4, 0);
    tank.rotation.x = Math.PI / 2;
    group.add(tank);

    // Tank roof
    const roof = new THREE.Mesh(
      new THREE.CylinderGeometry(2.2, 2.2, 0.5, 16),
      steel
    );
    roof.position.set(-4 + i * 6, 8.25, 0);
    roof.rotation.x = Math.PI / 2;
    group.add(roof);
  }

  return group;
}

/**
 * Admin building with parking
 * @returns {THREE.Group}
 */
function createAdminBuilding() {
  const group = new THREE.Group();
  group.name = 'admin_building';

  // Main building (ESTIMATE: 20m x 15m x 6m)
  const building = new THREE.Mesh(
    new THREE.BoxGeometry(20, 6, 15),
    brick
  );
  building.position.set(0, 3, 0);
  group.add(building);

  // Parking lot (ESTIMATE: 50m x 30m, 0.2m tall)
  const parking = new THREE.Mesh(
    new THREE.BoxGeometry(50, 0.2, 30),
    concrete
  );
  parking.position.set(0, 0.1, 0);
  group.add(parking);

  // Parking lines (ESTIMATE: 10 spaces)
  for (let i = 0; i < 10; i++) {
    const line = new THREE.Mesh(
      new THREE.BoxGeometry(6, 0.05, 0.2),
      new THREE.MeshStandardMaterial({ color: 0xffffff })
    );
    line.position.set(-22 + i * 6, 0.125, -13);
    group.add(line);
  }

  return group;
}

/**
 * Roads connecting plant components
 * @returns {THREE.Group}
 */
function createRoads() {
  const group = new THREE.Group();
  group.name = 'roads';

  // Main road (ESTIMATE: 4m wide, 200m long)
  const road = new THREE.Mesh(
    new THREE.BoxGeometry(200, 0.3, 4),
    new THREE.MeshStandardMaterial({ color: 0x333333 })
  );
  road.position.set(0, 0.15, 0);
  group.add(road);

  // Side roads (ESTIMATE: 3 side roads)
  for (let i = 0; i < 3; i++) {
    const sideRoad = new THREE.Mesh(
      new THREE.BoxGeometry(50, 0.3, 4),
      new THREE.MeshStandardMaterial({ color: 0x333333 })
    );
    sideRoad.position.set(-100 + i * 80, 0.15, 0);
    sideRoad.rotation.y = Math.PI / 2;
    group.add(sideRoad);
  }

  return group;
}

/**
 * Perimeter fence
 * @returns {THREE.Group}
 */
function createFence() {
  const group = new THREE.Group();
  group.name = 'fence';

  // Fence posts (ESTIMATE: 100 posts around perimeter)
  const postGeometry = new THREE.CylinderGeometry(0.1, 0.1, 2, 8);
  const postMaterial = steel;

  for (let i = 0; i < 100; i++) {
    const angle = (i / 100) * Math.PI * 2;
    const radius = 80;

    const post = new THREE.Mesh(postGeometry, postMaterial);
    post.position.set(Math.cos(angle) * radius, 1, Math.sin(angle) * radius);
    group.add(post);
  }

  // Fence rails (ESTIMATE: 3 horizontal rails)
  const railGeometry = new THREE.CylinderGeometry(0.05, 0.05, 1, 8);
  const railMaterial = steel;

  for (let j = 0; j < 3; j++) {
    for (let i = 0; i < 100; i++) {
      const angle = (i / 100) * Math.PI * 2;
      const radius = 80;

      const rail = new THREE.Mesh(railGeometry, railMaterial);
      rail.position.set(Math.cos(angle) * radius, 0.5 + j * 0.8, Math.sin(angle) * radius);
      rail.lookAt(0, 0, 0);
      group.add(rail);
    }
  }

  return group;
}

// Export node names for reference
export const WATER_TREATMENT_PLANT_NODES = [
  'headworks',
  'rapid_mix',
  'flocculation',
  'sedimentation',
  'filter_building',
  'ozone_building',
  'uv_building',
  'clearwell',
  'high_lift',
  'chemical_building',
  'admin_building',
  'roads',
  'fence'
];
