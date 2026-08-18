# Publishing the installer to npm

The package is ready for npm-style distribution but has **not** been published automatically.

## 1. Check package name availability

If `autonomous-product-factory-codex-installer` is unavailable, change `package.json:name`.

## 2. Authenticate

```bash
npm login
```

## 3. Dry run

```bash
npm pack --dry-run
```

## 4. Publish

```bash
npm publish --access public
```

Then users can run:

```bash
npx autonomous-product-factory-codex-installer@latest install
```

## Release policy

Increment the npm package version whenever the bundled Product Factory changes.
The `update` command preserves the project's selected language/models while refreshing the bundled skill and agents.
