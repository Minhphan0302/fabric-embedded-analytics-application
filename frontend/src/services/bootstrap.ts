import { OperationsService } from './operations';
import { SyntheticDataService } from './data';
import { EnvironmentService } from './environment';
import { DemoSecurity } from './security';
const data=new SyntheticDataService(),environment=new EnvironmentService();
const security=new DemoSecurity(data,environment);
export const services={data,environment,security,operations:new OperationsService(data,environment,security)};
