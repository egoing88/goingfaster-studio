import {chromium} from 'playwright-core';
import {serve} from './server.mjs';
import {existsSync} from 'node:fs';
import {resolve,join} from 'node:path';
const [model,output]=process.argv.slice(2);
if(!output || existsSync(output)) throw Error('Usage: npm run capture -- input.glb NEW.png');
const exe=[process.env.STUDIO_BROWSER,...[process.env.ProgramFiles,process.env['ProgramFiles(x86)']].filter(Boolean).flatMap(dir=>[join(dir,'Google/Chrome/Application/chrome.exe'),join(dir,'Microsoft/Edge/Application/msedge.exe')])].find(p=>p && existsSync(p));
if(!exe) throw Error('Set STUDIO_BROWSER to a Chrome or Edge executable.');
const {server,url}=await serve(model);
let browser;
try{
    browser=await chromium.launch({executablePath:exe,headless:true});
    const page=await browser.newPage({viewport:{width:3840,height:2160},deviceScaleFactor:1});
    await page.goto(url+'/?capture');
    await page.waitForSelector('html[data-ready="yes"]',{timeout:30000});
    await page.screenshot({path:resolve(output)});
}finally{await browser?.close();server.close();}

