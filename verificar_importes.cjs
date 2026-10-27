// QA en un navegador real, con formularios aislados: no escribe en la base de datos.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {chromium}=require(path.join(os.tmpdir(),'balance-fase3-browser/node_modules/playwright'));
const code=fs.readFileSync(path.join(__dirname,'static/js/app.js'),'utf8');
const names=['amount','payment_amount','initial_balance','original_amount','expected_amount','target_amount','credit_limit','monthly_income','loan_installment_amount'];
const fixture=`<!doctype html><html><body data-user="test" data-path="/prueba-formato">
<form method="post" action="/prueba-formato">
<input type="hidden" name="_request_id" value="d6d94a97-13b7-4581-9e60-4e0de74536cf">
${names.map(name=>`<input type="number" name="${name}" step="0.01" ${name==='amount'?'min="0.01" required':''} ${name==='credit_limit'?'max="5000000"':''} value="${name==='monthly_income'?'1234567.50':name==='initial_balance'?'-3000000.25':''}">`).join('')}
<input type="number" name="annual_interest_rate" value="12.5">
<input type="number" name="installment_count" value="12">
<input type="number" name="closing_day" value="20"><input name="last_four" value="1234">
<button type="submit">Guardar</button></form><script>${code}</script></body></html>`;

async function main(){
  const browser=await chromium.launch({executablePath:'C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe',headless:true});
  try{
    const page=await browser.newPage();
    const faults=[];page.on('pageerror',error=>faults.push(error.message));
    let submitted=null;
    await page.route('**/prueba-formato',async route=>{
      if(route.request().method()==='POST'){
        submitted=new URLSearchParams(route.request().postData());
        await route.fulfill({contentType:'text/html',body:'<h1>Recibido</h1>'});
      }else await route.fulfill({contentType:'text/html',body:fixture});
    });
    await page.goto('http://127.0.0.1:5000/prueba-formato');
    const field=name=>page.locator(`[name="${name}"]`).first();
    assert.equal(await field('monthly_income').inputValue(),'1.234.567,50');
    assert.equal(await field('initial_balance').inputValue(),'-3.000.000,25');
    for(const name of names){
      await field(name).fill('3000000');
      assert.equal(await field(name).inputValue(),'3.000.000',name);
      assert.equal(await field(name).getAttribute('type'),'text');
    }
    for(const name of ['annual_interest_rate','installment_count','closing_day'])assert.equal(await field(name).getAttribute('type'),'number');
    assert.equal(await field('last_four').inputValue(),'1234');
    console.log('OK: Separación de miles en todos los importes; tasas, cuotas, días y tarjetas conservan su formato.');

    await field('amount').fill('');
    await field('amount').pressSequentially('3000000');
    assert.equal(await field('amount').inputValue(),'3.000.000');
    await field('amount').press('Home');await field('amount').press('ArrowRight');
    await field('amount').pressSequentially('2');
    assert.equal(await field('amount').inputValue(),'32.000.000');
    assert.equal(await field('amount').evaluate(el=>el.selectionStart),2);
    await field('amount').fill('1234');await field('amount').press('Home');
    await field('amount').press('ArrowRight');await field('amount').press('ArrowRight');
    await field('amount').press('Backspace');assert.equal(await field('amount').inputValue(),'234');
    await field('amount').fill('1234');await field('amount').press('Home');await field('amount').press('ArrowRight');
    await field('amount').press('Delete');assert.equal(await field('amount').inputValue(),'134');
    console.log('OK: Escritura y edición en el medio del importe, con borrado junto a los puntos.');

    await field('amount').fill('3.000.000,50');
    assert.equal(await field('amount').inputValue(),'3.000.000,50');
    assert.equal(await field('amount').evaluate(el=>el.checkValidity()),true);
    await field('amount').fill('0');assert.equal(await field('amount').evaluate(el=>el.checkValidity()),false);
    await field('amount').fill('1,234');assert.equal(await field('amount').evaluate(el=>el.checkValidity()),false);
    await field('amount').fill('12abc');assert.equal(await field('amount').evaluate(el=>el.checkValidity()),false);
    await field('amount').fill('3000000,50');
    await field('credit_limit').fill('5000001');assert.equal(await field('credit_limit').evaluate(el=>el.checkValidity()),false);
    await field('credit_limit').fill('5000000');
    console.log('OK: Importes pegados, decimales con coma y validaciones de mínimo, máximo y texto inválido.');

    await page.evaluate(()=>{
      const row=document.createElement('input');row.type='number';row.name='payment_amount';row.step='0.01';
      document.querySelector('form').append(row);
    });
    const second=page.locator('[name="payment_amount"]').nth(1);
    await second.fill('1250000,75');assert.equal(await second.inputValue(),'1.250.000,75');
    await field('initial_balance').fill('-3000000,25');
    const payload=await page.locator('form').evaluate(form=>[...new FormData(form).entries()]);
    assert.deepEqual(payload.filter(([key])=>key==='payment_amount').map(([,value])=>value),['3000000','1250000.75']);
    assert.equal(new Map(payload).get('initial_balance'),'-3000000.25');
    assert.equal(new Map(payload).get('amount'),'3000000.50');
    const stored=await page.evaluate(()=>JSON.parse(sessionStorage.getItem(Object.keys(sessionStorage)[0])));
    assert.equal(stored.values.amount[0],'3000000.50');
    await page.reload();assert.equal(await field('amount').inputValue(),'3.000.000,50');
    console.log('OK: Pagos dinámicos y repetidos, valores enviados sin separadores y recuperación de borradores.');

    await Promise.all([page.waitForURL('**/prueba-formato',{waitUntil:'load'}),page.getByRole('button',{name:'Guardar'}).click()]);
    await page.getByRole('heading',{name:'Recibido'}).waitFor();
    assert.equal(submitted.get('amount'),'3000000.50');
    assert.equal(submitted.get('initial_balance'),'-3000000.25');
    assert.deepEqual(faults,[]);
    console.log('OK: Envío HTML real conserva los importes exactos y no produce errores de JavaScript.');
  }finally{await browser.close();}
}
main().catch(error=>{console.error(error);process.exitCode=1;});
