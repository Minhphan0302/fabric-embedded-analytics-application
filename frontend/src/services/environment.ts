import type { IEnvironmentService } from './contracts';
import { environments, type Environment } from './types';
export class EnvironmentService implements IEnvironmentService {
 private current:Environment = 'PROD';
 get(){return this.current;}
 set(environment:Environment){if(!environments.includes(environment)) throw new Error('Invalid environment'); this.current=environment;}
}
