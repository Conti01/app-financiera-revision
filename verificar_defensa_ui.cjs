// Interfaz contra la base temporal de verificar_defensa.py.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {chromium}=require(path.join(os.tmpdir(),'balance-fase3-browser/node_modules/playwright'));
async function main(){
  const config=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
  const browser=await chromium.launch({executablePath:'C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe',headless:true});
  try{
    const page=await browser.newPage({viewport:{width:1440,height:1100}}),faults=[];
    page.on('pageerror',e=>faults.push(e.message));
    page.on('response',r=>{if(r.status()>=500)faults.push(`${r.status()} ${r.url()}`);});
    await page.goto(config.base+'/login');
    await page.locator('.acceso').screenshot({path:path.join(config.output,'01-login.png')});
    await page.locator('[name="email"]').fill(config.email);
    await page.locator('[name="password"]').fill(config.password);
    await Promise.all([page.waitForURL(config.base+'/'),page.locator('button[type="submit"]').click()]);
    await page.setViewportSize({width:768,height:1000});
    await page.locator('.resumen').screenshot({path:path.join(config.output,'02-resumen.png')});
    await page.setViewportSize({width:1440,height:1100});
    await page.goto(config.base+'/deudas');
    await page.locator('#loan-form [name="loan_installment_amount"]').fill('550000');
    await page.locator('#loan-form [name="original_amount"]').fill('6000000');
    assert.match(await page.locator('#loan-total').innerText(),/6\.600\.000,00/);
    assert.match(await page.locator('#loan-total').innerText(),/600\.000,00/);
    assert.equal(await page.locator('[name="loan_installment_amount"]').inputValue(),'550.000');
    assert.equal(await page.locator('[name="annual_interest_rate"]').isDisabled(),true);
    await page.locator('#loan-mode').selectOption('DAILY');
    assert.equal(await page.locator('[name="annual_interest_rate"]').isDisabled(),false);
    assert.equal(await page.locator('[name="loan_installment_amount"]').isDisabled(),true);
    await page.locator('#loan-mode').selectOption('FIXED');
    await page.locator('#loan-direction').selectOption('RECEIVABLE');
    assert.match(await page.locator('#loan-direction-help').innerText(),/Debes tener saldo/);
    await page.locator('#loan-direction').selectOption('PAYABLE');
    assert.match(await page.locator('#loan-direction-help').innerText(),/No necesitas saldo/);
    await page.getByText('Calendario de 12 cuotas',{exact:true}).click();
    const card=await page.locator('[data-debt]').boundingBox();
    const third=await page.locator('[data-debt] tbody tr').nth(2).boundingBox();
    await page.screenshot({path:path.join(config.output,'04-calendario.png'),clip:{x:card.x,y:card.y,width:card.width,height:third.y+third.height-card.y+8}});
    await page.screenshot({path:path.join(config.output,'03-prestamos.png'),fullPage:true});
    await page.getByText('Calendario de 12 cuotas',{exact:true}).click();
    await page.locator('[data-debt]').screenshot({path:path.join(config.output,'06-anular-prestamo.png')});
    for(const width of [375,768,1440]){
      await page.setViewportSize({width,height:1000});
      for(const route of ['/deudas','/categorias','/cuentas','/gastos']){
        await page.goto(config.base+route);
        assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false,`${route} a ${width}`);
      }
    }
    await page.goto(config.base+'/categorias');
    const categories=await page.locator('.dos-columnas>.panel').nth(1).boundingBox();
    const secondCategory=await page.locator('.tarjeta').nth(1).boundingBox();
    await page.screenshot({path:path.join(config.output,'05-categorias.png'),clip:{x:categories.x,y:categories.y,width:categories.width,height:secondCategory.y+secondCategory.height-categories.y+12}});
    assert.deepEqual(faults,[]);
    console.log('OK: Modos de préstamo, importes, textos según dirección y 12 vistas sin errores ni desbordamientos.');
  }finally{await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
