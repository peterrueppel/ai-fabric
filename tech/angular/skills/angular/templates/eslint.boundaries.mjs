// Vorlage des Bindings "angular": setzt die Regeln aus fabric-method:ports-adapters durch.
// In eslint.config.mjs einbinden:  import boundariesConfig from './eslint.boundaries.mjs';
//                                   export default [...andereConfigs, ...boundariesConfig];
// Benötigt: eslint-plugin-boundaries, eslint-import-resolver-typescript
// Syntax für eslint-plugin-boundaries 5; die Regeln nicht lockern, Ausnahmen nur per ADR.
import boundaries from 'eslint-plugin-boundaries';

const sameContext = (type) => [type, { context: '${from.context}' }];

export default [
  {
    files: ['src/app/**/*.ts'],
    plugins: { boundaries },
    settings: {
      'import/resolver': { typescript: { alwaysTryTypes: true } },
      'boundaries/include': ['src/app/**/*'],
      'boundaries/elements': [
        { type: 'shared', pattern: 'src/app/shared' },
        { type: 'domain', pattern: 'src/app/*/domain', capture: ['context'] },
        { type: 'application', pattern: 'src/app/*/application', capture: ['context'] },
        { type: 'adapter', pattern: 'src/app/*/adapter', capture: ['context'] },
        { type: 'ui', pattern: 'src/app/*/ui', capture: ['context'] },
      ],
    },
    rules: {
      'boundaries/element-types': [
        'error',
        {
          default: 'disallow',
          message: 'Ports & Adapters: ${file.type} (${file.context}) darf nicht von ${dependency.type} (${dependency.context}) abhängen',
          rules: [
            { from: 'shared', allow: ['shared'] },
            { from: 'domain', allow: [sameContext('domain'), 'shared'] },
            { from: 'application', allow: [sameContext('domain'), sameContext('application'), 'shared'] },
            { from: 'adapter', allow: [sameContext('domain'), sameContext('application'), sameContext('adapter'), 'shared'] },
            { from: 'ui', allow: [sameContext('domain'), sameContext('application'), sameContext('ui'), 'shared'] },
          ],
        },
      ],
      'boundaries/external': [
        'error',
        {
          default: 'allow',
          rules: [{ from: 'domain', disallow: ['@angular/*', 'rxjs', 'rxjs/*'] }],
        },
      ],
    },
  },
];
