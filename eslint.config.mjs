export default [{ignores:['**/dist/**','**/node_modules/**','local/**']}, {
  files:['apps/web/*.js','scripts/*frontend*.cjs','scripts/build_frontend.cjs'],
  languageOptions:{ecmaVersion:'latest',sourceType:'module'},
  rules:{'no-dupe-args':'error','no-dupe-keys':'error','no-duplicate-case':'error',
    'no-unreachable':'error','no-unsafe-finally':'error','no-constant-condition':'error',
    'no-async-promise-executor':'error','valid-typeof':'error','no-unexpected-multiline':'error',
    'no-unused-vars':['error',{args:'none',caughtErrors:'none'}]},
}];
