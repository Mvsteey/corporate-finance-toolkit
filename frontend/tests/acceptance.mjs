import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import {mkdir} from 'node:fs/promises';
await mkdir('test-artifacts',{recursive:true});
const browser=await chromium.launch({headless:true});
try {
  const page=await browser.newPage({acceptDownloads:true});
  const errors=[];
  await page.setViewportSize({width:1440,height:1000});
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:5173');
  await page.getByRole('heading',{name:'Cost of Capital Analytics',exact:true}).waitFor();
  await page.screenshot({path:'test-artifacts/dashboard.png',fullPage:true});
  await page.getByRole('button',{name:'Calculator',exact:true}).click();
  await page.getByRole('heading',{name:'Capital model calculator'}).waitFor();
  await page.getByRole('button',{name:'Inspect data quality'}).click();
  await page.getByRole('heading',{name:'Research data inventory · 2013–2026'}).waitFor();
  await page.getByText('CRP · No installed data',{exact:true}).waitFor();
  await page.getByRole('button',{name:'Load research library'}).click();
  await page.getByText('No local research datasets installed for this category.',{exact:true}).waitFor();
  await page.getByRole('button',{name:'Load US historical ERP'}).click();
  await page.getByRole('button',{name:'Apply',exact:true}).first().waitFor();
  await page.getByRole('button',{name:'Check annual coverage'}).click();
  await page.getByText('92.86%',{exact:true}).waitFor();
  await page.getByRole('button',{name:'Apply',exact:true}).first().click();
  await page.screenshot({path:'test-artifacts/calculator.png',fullPage:true});
  await page.getByRole('button',{name:'Scenarios',exact:true}).click();
  await page.getByRole('heading',{name:'Risk & scenario analysis'}).waitFor();
  await page.screenshot({path:'test-artifacts/scenarios.png',fullPage:true});
  await page.getByRole('button',{name:'Reports',exact:true}).click();
  await page.getByRole('heading',{name:'Research reports'}).waitFor();
  for(const [label,ext] of [['Excel workbook','xlsx'],['PDF research report','pdf']]){
    const [download]=await Promise.all([page.waitForEvent('download'),page.getByRole('button',{name:label,exact:true}).click()]);
    assert.equal(download.suggestedFilename(),'capital-research.'+ext);
    assert.equal(await download.failure(),null);
    await download.saveAs('test-artifacts/capital-research.'+ext);
  }
  await page.screenshot({path:'test-artifacts/reports.png',fullPage:true});
  assert.deepEqual(errors,[]);
} finally { await browser.close(); }
