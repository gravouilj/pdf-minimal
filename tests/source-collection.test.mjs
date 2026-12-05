// SPDX-License-Identifier: AGPL-3.0-only
import test from 'node:test';
import assert from 'node:assert/strict';
import {literalSources,candidateRecipes,safeName} from '../src/source-collection.js';
const hash='a'.repeat(64);
test('literal source and resource pairs, no bottle hashes',()=>{
 const s='url "https://example.org/a.tar.gz"\nsha256 "'+hash+'"\nbottle do\n sha256 arm64: "'+hash+'"\nend\nresource "font" do\n url "https://example.org/font.tar.gz"\n sha256 "'+hash+'"\nend';
 assert.equal(literalSources(s).items.length,2);
});
test('unverified or interpolated input is not downloaded',()=>{
 const s='url "https://example.org/#{version}.tar.gz"\nsha256 "'+hash+'"\nurl "https://example.org/other"\nversion "1"\nsha256 "'+hash+'"';
 const r=literalSources(s);assert.equal(r.items.length,0);assert.equal(r.unresolved.length,2);
});
test('reject unsafe recipe path and unsupported target',()=>{
 assert.equal(safeName('../secret'),false);
 assert.throws(()=>candidateRecipes({target:'macOS-arm64',homebrew_recipe_hints:[{formula:'../secret',file:'x.rb'}]}));
 assert.throws(()=>candidateRecipes({target:'Windows-x64',homebrew_recipe_hints:[]}));
});

test('stable archives with intervening mirrors, only HTTPS alternatives',()=>{
 const s='  url "https://example.org/a.tar.gz"\n  mirror "http://example.org/a.tar.gz"\n  mirror "https://mirror.example.org/a.tar.gz"\n  sha256 "'+hash+'"';
 const r=literalSources(s);assert.equal(r.items.length,1);assert.deepEqual(r.items[0].mirrors,['https://mirror.example.org/a.tar.gz']);assert.equal(r.ignored.length,1);
});
test('allow exact GitHub full-index patch query and ignore livecheck/head blocks',()=>{
 const s='  livecheck do\n    url :stable\n  end\n  head do\n    url "https://example.org/git", branch: "main"\n  end\n  patch do\n    url "https://github.com/org/repo/commit/abc.patch?full_index=1"\n    sha256 "'+hash+'"\n  end';
 const r=literalSources(s);assert.equal(r.items.length,1);assert.equal(r.unresolved.length,0);assert.equal(r.ignored.length,2);
});
test('reject arbitrary query, mismatched indentation and unrelated checksum',()=>{
 const s='url "https://example.org/a?token=secret"\nsha256 "'+hash+'"\nurl "https://example.org/b"\n  sha256 "'+hash+'"\nurl "https://example.org/c"\nversion "1"\nsha256 "'+hash+'"';
 assert.equal(literalSources(s).items.length,0);
});
