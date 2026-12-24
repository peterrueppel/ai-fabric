import { defineConfig } from '@playwright/test';
import { defineBddConfig } from 'playwright-bdd';

/** Stories der umgesetzten Operationen. Jeder Slice ergänzt seine. */
const stories = ['${ctx}/${operation}'];

const testDir = defineBddConfig({
  featuresRoot: '../../konzeption/stories',
  features: stories.map((story) => `../../konzeption/stories/${story}/acceptance-tests/*.feature`),
  steps: 'schritte/**/*.ts',
});

export default defineConfig({
  testDir,
  workers: 1, // alle Szenarien teilen sich eine Datenbank
  forbidOnly: true,
  reporter: [['list'], ['html', { open: 'never' }]],
  use: { baseURL: 'http://localhost:${frontendPort}', locale: 'de-DE', trace: 'retain-on-failure' },
  webServer: [
    {
      command: '${startBackend}',
      cwd: '../../${backendPath}',
      port: ${backendPort},
      reuseExistingServer: false,
      timeout: 180_000,
    },
    {
      command: '${startFrontend}',
      cwd: '../../${frontendPath}',
      port: ${frontendPort},
      reuseExistingServer: false,
      timeout: 180_000,
    },
  ],
});
