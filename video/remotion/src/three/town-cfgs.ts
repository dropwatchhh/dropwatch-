import type { TownCfg } from './town-core';
export const TOWNS: Record<string, TownCfg> = {
  marlow: { id: 'marlow', layout: 'mainStreet', landmark: 'radioTower', walls: ['#d9a894', '#cfa088', '#dcb8a2', '#b8907c'], trim: '#e9d9cf', roof: '#4a3030', roofStyle: 'flat', glow: '#ffb765', shopGlass: '#9a78d8',
    asphalt: '#585458', pave: '#b8a094', yard: '#4a2a28', sky: ['#1f0305', '#7a0909', '#c0301c'], fog: ['#7a1010', 0.0072], weather: 'ash', ambience: 'hum', key: '#ffb88c', keyI: 3.0, hemi: ['#ff5a3a', '#3a2018', 1.9], lampsOn: false, shops: 0.12, treeRing: true,
    anchors: { street: [0, 0, 0], landmark: [0, 0, -150], woods: [0, 0, -130] } },
  ashgrove: { id: 'ashgrove', layout: 'crossroads', landmark: 'clockTower', walls: ['#9ab8bc', '#8aa4aa', '#a8c4c0', '#7a94a0'], trim: '#e8f0ee', roof: '#3a4a58', roofStyle: 'gable', glow: '#ffd27a', shopGlass: '#5ac8c0',
    asphalt: '#525c68', pave: '#9aa8b6', yard: '#26363c', sky: ['#12041a', '#5a0a34', '#d0402a'], fog: ['#4a0a2a', 0.013], weather: 'rain', ambience: 'rain', key: '#ffa0b4', keyI: 2.6, hemi: ['#e8607a', '#201820', 1.5], lampsOn: true, shops: 0.3, treeRing: false,
    anchors: { street: [0, 0, -100], landmark: [0, 0, 0], woods: [0, 0, 300] } },
  mirror: { id: 'mirror', layout: 'ring', landmark: 'church', walls: ['#a898b8', '#9888a8', '#b8a8c4', '#8878a0'], trim: '#e8dcf2', roof: '#2a2030', roofStyle: 'gable', glow: '#ff5a3a', shopGlass: '#c03a4a',
    asphalt: '#4e4258', pave: '#9a8aa6', yard: '#34243a', sky: ['#150010', '#6a0818', '#e03a18'], fog: ['#7a0c1c', 0.016], weather: 'dust', ambience: 'wind', key: '#ff9a82', keyI: 2.5, hemi: ['#e8505e', '#241420', 1.4], mirrored: true, lampsOn: false, shops: 0.1, treeRing: true,
    anchors: { street: [0, 0, -150], landmark: [0, 0, 0], woods: [0, 0, 280] } },
  elm: { id: 'elm', layout: 'culdesac', landmark: 'waterTower', walls: ['#a0b09a', '#b8b090', '#8a9a88', '#c0a890'], trim: '#f0ead8', roof: '#4a3a30', roofStyle: 'gable', glow: '#ffd890', shopGlass: '#9ab8a0',
    asphalt: '#4c4852', pave: '#a0a096', yard: '#2e3a28', sky: ['#200608', '#8a1a0a', '#e8602a'], fog: ['#8a2210', 0.013], weather: 'fireflies', ambience: 'night', key: '#ffbc96', keyI: 2.5, hemi: ['#ff7a48', '#28221a', 1.4], lampsOn: true, shops: 0.0, treeRing: true,
    anchors: { street: [0, 0, 0], landmark: [60, 0, -270], woods: [0, 0, -250] } },
};
