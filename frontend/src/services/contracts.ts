import type { DatasetMap, DatasetName, Environment } from './types';
export interface IDataService { load<K extends DatasetName>(name:K):Promise<readonly DatasetMap[K][]>; clear():void }
export interface IEnvironmentService { get():Environment; set(environment:Environment):void }
