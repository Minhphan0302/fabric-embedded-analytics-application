const fs = require('node:fs');
const path = require('node:path');

const {
  EnvironmentService
} = require('../.compiled/environment.js');

const {
  DemoSecurity
} = require('../.compiled/security.js');

const {
  OperationsService
} = require('../.compiled/operations.js');

const DATA = path.resolve(
  __dirname,
  '../../data/synthetic'
);

class TestDataService {
  constructor() {
    this.datasets = new Map();
  }

  async load(name) {
    if (!this.datasets.has(name)) {
      const file = path.join(DATA, `${name}.json`);

      this.datasets.set(
        name,
        JSON.parse(fs.readFileSync(file, 'utf8'))
      );
    }

    return this.datasets.get(name);
  }

  clear() {
    this.datasets.clear();
  }

  replace(name, records) {
    this.datasets.set(name, records);
  }
}

function createServices() {
  const data = new TestDataService();
  const environment = new EnvironmentService();

  const security = new DemoSecurity(
    data,
    environment
  );

  const operations = new OperationsService(
    data,
    environment,
    security
  );

  return {
    data,
    environment,
    security,
    operations
  };
}

module.exports = {
  TestDataService,
  createServices
};
