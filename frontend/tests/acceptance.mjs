import { chromium } from 'playwright';
import assert from 'node:assert/strict';
const browser=await chromium.launch({headless:true});
try {
  const page=await browser.newPage({acceptDownloads:true});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:5173');
  await page.getByRole('heading',{name:'Cost of Capital Analytics',exact:true}).waitFor();
  await page.getByRole('button',{name:'Calculator',exact:true}).click();
  await page.getByRole('heading',{name:'Capital model calculator'}).waitFor();
  await page.getByRole('button',{name:'Load US historical ERP'}).click();
  await page.getByRole('button',{name:'Apply',exact:true}).first().waitFor();
  await page.getByRole('button',{name:'Apply',exact:true}).first().click();
  await page.getByRole('button',{name:'Scenarios',exact:true}).click();
  await page.getByRole('heading',{name:'Risk & scenario analysis'}).waitFor();
  await page.getByRole('button',{name:'Reports',exact:true}).click();
  await page.getByRole('heading',{name:'Research reports'}).waitFor();
  for(const [label,ext] of [['Excel workbook','xlsx'],['PDF research report','pdf']]){
    const [download]=await Promise.all([page.waitForEvent('download'),page.getByRole('button',{name:label,exact:true}).click()]);
    assert.equal(download.suggestedFilename(),'capital-research.'+ext);
    assert.equal(await download.failure(),null);
  }
  assert.deepEqual(errors,[]);
} finally { await browser.close(); }
