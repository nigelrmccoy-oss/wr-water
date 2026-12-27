import * as THREE from 'three';

/** @returns {THREE.Group} */
export function buildWellHouse() {
  const group = new THREE.Group();
  group.name = 'well_house';

  // Materials (shared across nodes)
  const concrete = new THREE.MeshStandardMaterial({ color: 0x8b8b8b, roughness: 0.7 });
  const steel = new THREE.MeshStandardMaterial({ color: 0xc0c0c0, metalness: 0.8, roughness: 0.3 });
  const brick = new THREE.MeshStandardMaterial({ color: 0xa52a2a, roughness: 0.6 });
  const water = new THREE.MeshStandardMaterial({ color: 0x4a90e2, roughness: 0.2 });
  const glass = new THREE.MeshStandardMaterial({ color: 0x2a2a4a, transparent: true, opacity: 0.3, roughness: 0.1 });

  // Create main building node
  const headworks = new THREE.Group();
  headworks.name = 'headworks';

  // Main building structure (8x6x4.5m)
  const building = new THREE.Mesh(
    new THREE.BoxGeometry(8, 4.5, 6),
    brick
  );
  building.position.y = 2.25;
  headworks.add(building);

  // Roof (flat roof with slight pitch)
  const roof = new THREE.Mesh(
    new THREE.BoxGeometry(8.2, 0.3, 6.2),
    concrete
  );
  roof.position.y = 4.65;
  headworks.add(roof);

  // Roof hatch for pump removal
  const hatch = new THREE.Mesh(
    new THREE.BoxGeometry(1.2, 0.2, 1.2),
    steel
  );
  hatch.position.set(0, 4.75, -2.5);
  headworks.add(hatch);

  // Louvered vent on side
  const vent = new THREE.Mesh(
    new THREE.BoxGeometry(1, 0.8, 0.2),
    steel
  );
  vent.position.set(3.8, 2.5, -3);
  headworks.add(vent);

  // Chemical room annex (small extension)
  const chemicalRoom = new THREE.Mesh(
    new THREE.BoxGeometry(2, 3, 2),
    brick
  );
  chemicalRoom.position.set(-4.5, 1.5, 0);
  headworks.add(chemicalRoom);

  // Transformer pad
  const pad = new THREE.Mesh(
    new THREE.BoxGeometry(3, 0.1, 2),
    concrete
  );
  pad.position.set(0, 0.05, -4);
  headworks.add(pad);

  // Gravel lot (simplified as plane)
  const lot = new THREE.Mesh(
    new THREE.PlaneGeometry(15, 15),
    concrete
  );
  lot.rotation.x = -Math.PI / 2;
  lot.position.y = 0.05;
  headworks.add(lot);

  // Short fence posts (instanced)
  const fencePostGeo = new THREE.CylinderGeometry(0.05, 0.05, 1, 8);
  const fencePostMat = steel;
  const fencePostCount = 12;
  const fenceGroup = new THREE.Group();

  for (let i = 0; i < fencePostCount; i++) {
    const angle = (i / fencePostCount) * Math.PI * 2;
    const x = Math.cos(angle) * 6;
    const z = Math.sin(angle) * 6;
    const post = new THREE.Mesh(fencePostGeo, fencePostMat);
    post.position.set(x, 0.5, z);
    fenceGroup.add(post);
  }

  headworks.add(fenceGroup);

  // Well head kiosk node
  const well_head = new THREE.Group();
  well_head.name = 'well_head';

  // Kiosk structure
  const kiosk = new THREE.Mesh(
    new THREE.BoxGeometry(2, 2.5, 2),
    concrete
  );
  kiosk.position.y = 1.25;
  well_head.add(kiosk);

  // Well casing (cylinder)
  const casing = new THREE.Mesh(
    new THREE.CylinderGeometry(0.3, 0.3, 1.5, 16),
    steel
  );
  casing.position.y = 0.75;
  well_head.add(casing);

  // Well cap
  const cap = new THREE.Mesh(
    new THREE.CylinderGeometry(0.4, 0.4, 0.1, 16),
    steel
  );
  cap.position.y = 1.5;
  well_head.add(cap);

  // Add nodes to main group
  group.add(headworks);
  group.add(well_head);

  return group;
}

export const WELL_HOUSE_NODES = ['headworks', 'well_head'];
