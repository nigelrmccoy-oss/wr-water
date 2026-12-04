import * as THREE from 'three';

/** @returns {THREE.Group} */
export function buildAsrSite() {
  const group = new THREE.Group();
  group.name = 'asr_site';

  // Materials
  const concrete = new THREE.MeshStandardMaterial({ color: 0x808080, roughness: 0.7 });
  const steel = new THREE.MeshStandardMaterial({ color: 0xc0c0c0, metalness: 0.8, roughness: 0.3 });
  const brick = new THREE.MeshStandardMaterial({ color: 0xa04040, roughness: 0.6 });
  const water = new THREE.MeshStandardMaterial({ color: 0x40a0d0, roughness: 0.2, metalness: 0.1 });
  const glass = new THREE.MeshStandardMaterial({ color: 0x202040, roughness: 0.1, metalness: 0.3 });

  // Well building (larger than normal well house)
  const wellBuilding = new THREE.Group();
  wellBuilding.name = 'well_building';

  // Main building structure
  const buildingWidth = 8;
  const buildingDepth = 6;
  const buildingHeight = 4;
  const building = new THREE.Mesh(
    new THREE.BoxGeometry(buildingWidth, buildingHeight, buildingDepth),
    brick
  );
  building.position.y = buildingHeight / 2;
  wellBuilding.add(building);

  // Roof
  const roof = new THREE.Mesh(
    new THREE.ConeGeometry(buildingWidth * 0.6, buildingHeight * 0.5, 8),
    concrete
  );
  roof.position.y = buildingHeight + roof.geometry.parameters.height / 2;
  roof.rotation.x = Math.PI / 2;
  wellBuilding.add(roof);

  // Open bay (missing wall section)
  const bayWidth = 3;
  const bayHeight = 2.5;
  const bayDepth = 0.2;
  const bay = new THREE.Mesh(
    new THREE.BoxGeometry(bayWidth, bayHeight, bayDepth),
    concrete
  );
  bay.position.set(0, buildingHeight / 2 - bayHeight / 2, buildingDepth / 2 - bayDepth / 2);
  wellBuilding.add(bay);

  // Injection/Recovery piping manifold
  const manifold = new THREE.Group();
  manifold.name = 'piping_manifold';

  // Vertical pipes
  const pipeRadius = 0.1;
  const pipeHeight = 2;
  const pipe1 = new THREE.Mesh(
    new THREE.CylinderGeometry(pipeRadius, pipeRadius, pipeHeight, 16),
    steel
  );
  pipe1.position.set(-1.5, pipeHeight / 2, 0);
  manifold.add(pipe1);

  const pipe2 = new THREE.Mesh(
    new THREE.CylinderGeometry(pipeRadius, pipeRadius, pipeHeight, 16),
    steel
  );
  pipe2.position.set(1.5, pipeHeight / 2, 0);
  manifold.add(pipe2);

  // Horizontal connecting pipe
  const connectingPipe = new THREE.Mesh(
    new THREE.CylinderGeometry(pipeRadius, pipeRadius, 3, 16),
    steel
  );
  connectingPipe.rotation.x = Math.PI / 2;
  connectingPipe.position.set(0, pipeHeight / 2, 0);
  manifold.add(connectingPipe);

  // Flow meter vault hatch
  const vault = new THREE.Group();
  vault.name = 'flow_meter_vault';

  const hatchRadius = 1;
  const hatch = new THREE.Mesh(
    new THREE.CylinderGeometry(hatchRadius, hatchRadius, 0.1, 16),
    concrete
  );
  hatch.position.set(0, 0.05, -buildingDepth / 2 - 0.5);
  vault.add(hatch);

  // Small treatment skid
  const skid = new THREE.Group();
  skid.name = 'treatment_skid';

  const skidWidth = 2;
  const skidDepth = 1.5;
  const skidHeight = 1.2;
  const skidBase = new THREE.Mesh(
    new THREE.BoxGeometry(skidWidth, skidHeight / 2, skidDepth),
    steel
  );
  skidBase.position.set(0, skidHeight / 4, 0);
  skid.add(skidBase);

  const skidTank = new THREE.Mesh(
    new THREE.CylinderGeometry(0.8, 0.8, skidHeight / 2, 16),
    water
  );
  skidTank.position.set(0, skidHeight / 2 + skidTank.geometry.parameters.height / 2, 0);
  skid.add(skidTank);

  // Fenced gravel pad
  const pad = new THREE.Group();
  pad.name = 'gravel_pad';

  const padSize = 12;
  const padThickness = 0.1;
  const padBase = new THREE.Mesh(
    new THREE.BoxGeometry(padSize, padThickness, padSize),
    concrete
  );
  padBase.position.y = padThickness / 2;
  pad.add(padBase);

  // Fence posts
  const postRadius = 0.05;
  const postHeight = 1.5;
  const postPositions = [
    [padSize / 2, 0, padSize / 2],
    [-padSize / 2, 0, padSize / 2],
    [-padSize / 2, 0, -padSize / 2],
    [padSize / 2, 0, -padSize / 2]
  ];

  for (const pos of postPositions) {
    const post = new THREE.Mesh(
      new THREE.CylinderGeometry(postRadius, postRadius, postHeight, 8),
      steel
    );
    post.position.set(pos[0], postHeight / 2, pos[2]);
    pad.add(post);
  }

  // Fence rails
  const railRadius = 0.02;
  const railHeight = 1.2;
  const railPositions = [
    [0, railHeight, padSize / 2],
    [0, railHeight, -padSize / 2],
    [padSize / 2, railHeight, 0],
    [-padSize / 2, railHeight, 0]
  ];

  for (const pos of railPositions) {
    const rail = new THREE.Mesh(
      new THREE.CylinderGeometry(railRadius, railRadius, padSize / 2, 8),
      steel
    );
    rail.rotation.z = Math.PI / 2;
    rail.position.set(pos[0], pos[1], pos[2]);
    pad.add(rail);
  }

  // Add all components to the main group
  group.add(wellBuilding);
  group.add(manifold);
  group.add(vault);
  group.add(skid);
  group.add(pad);

  return group;
}

export const ASR_SITE_NODES = [
  'well_building',
  'piping_manifold',
  'flow_meter_vault',
  'treatment_skid',
  'gravel_pad'
];
