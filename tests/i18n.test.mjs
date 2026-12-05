// SPDX-License-Identifier: AGPL-3.0-only
import test from 'node:test';
import assert from 'node:assert/strict';
import {messages,resolveLanguage,translate,translateError} from '../src/i18n.js';
test('all translations have identical keys and placeholders',()=>{
  const keys=Object.keys(messages.fr).sort();
  for(const [lang,entries] of Object.entries(messages)){
    assert.deepEqual(Object.keys(entries).sort(),keys,lang);
    for(const key of keys){
      assert.ok(entries[key].trim(),lang+': '+key);
      const tokens=s=>[...s.matchAll(/\{(\w+)\}/g)].map(m=>m[1]).sort();
      assert.deepEqual(tokens(entries[key]),tokens(messages.fr[key]),lang+': '+key);
    }
  }
});
test('system locale, override and English fallback',()=>{
  assert.equal(resolveLanguage('auto',['ko-KR','pt-BR']),'pt');
  assert.equal(resolveLanguage('auto',['ko-KR']),'en');
  assert.equal(resolveLanguage('de',['fr-FR']),'de');
  assert.equal(resolveLanguage('invalid',['es-ES']),'es');
});
test('interpolation and localized errors',()=>{
  assert.equal(translate('en','removed',{n:3}),'Pages removed: 3');
  assert.equal(translateError('es',messages.fr.badFormat),messages.es.badFormat);
  assert.equal(translateError('en','unknown'),messages.en.genericError);
});

test('new locales and Chinese scripts',()=>{
 for(const [locale,expected] of [['ja-JP','ja'],['zh-CN','zh-Hans'],['zh-Hant-HK','zh-Hant'],['zh-TW','zh-Hant'],['ar-SA','ar'],['hi-IN','hi']])assert.equal(resolveLanguage('auto',[locale]),expected);
});
