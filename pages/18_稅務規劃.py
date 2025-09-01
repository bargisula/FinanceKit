function calculateGiftTax(giftAmount) {
            const amount = giftAmount * 10000; // 轉為元
            const exemption = 2440000; // 免稅額244萬
            
            if (amount <= exemption) {
                return {
                    tax: 0,
                    process: `贈與金額 ${amount.toLoc<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>台灣稅負概要試算器</title>
    <style>
        body {
            font-family: 'Arial', 'Microsoft YaHei', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            margin: 0;
            padding: 20px;
            min-height: 100vh;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(45deg, #2c3e50, #4a6fa5);
            color: white;
            padding: 30px;
            text-align: center;
        }
        .header h1 {
            margin: 0;
            font-size: 2.5rem;
            font-weight: 300;
        }
        .content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 40px;
            padding: 40px;
        }
        .input-section {
            background: #f8f9ff;
            padding: 30px;
            border-radius: 12px;
            border: 1px solid #e1e8ff;
        }
        .result-section {
            background: #ffffff;
            padding: 30px;
            border-radius: 12px;
            border: 1px solid #e0e0e0;
        }
        .section-title {
            font-size: 1.5rem;
            color: #2c3e50;
            margin-bottom: 25px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }
        .input-group {
            margin-bottom: 20px;
        }
        .input-group label {
            display: block;
            margin-bottom: 8px;
            color: #34495e;
            font-weight: 500;
        }
        .input-group input, .input-group select {
            width: 100%;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        .input-group input:focus, .input-group select:focus {
            border-color: #667eea;
            outline: none;
        }
        .btn {
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;
            border: none;
            padding: 15px 30px;
            border-radius: 8px;
            font-size: 18px;
            cursor: pointer;
            width: 100%;
            margin-top: 20px;
            transition: transform 0.2s;
        }
        .btn:hover {
            transform: translateY(-2px);
        }
        .tax-result {
            background: #f8f9ff;
            border-left: 4px solid #667eea;
            padding: 15px;
            margin: 15px 0;
            border-radius: 0 8px 8px 0;
        }
        .tax-result h3 {
            margin: 0 0 10px 0;
            color: #2c3e50;
        }
        .tax-amount {
            font-size: 1.2rem;
            font-weight: bold;
            color: #e74c3c;
        }
        .calculation-process {
            background: #fff;
            border: 1px solid #e0e0e0;
            padding: 12px;
            margin: 10px 0;
            border-radius: 6px;
            font-size: 14px;
            color: #555;
            line-height: 1.6;
        }
        .tax-note {
            background: #e8f4f8;
            padding: 10px;
            margin: 8px 0;
            border-radius: 6px;
            font-size: 13px;
            color: #2c5f66;
            border-left: 3px solid #3498db;
        }
        .total-tax {
            background: linear-gradient(45deg, #2c3e50, #4a6fa5);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            margin-top: 20px;
        }
        .disclaimer {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            padding: 15px;
            margin-top: 20px;
            border-radius: 8px;
            font-size: 14px;
            color: #856404;
        }
        @media (max-width: 768px) {
            .content {
                grid-template-columns: 1fr;
                gap: 20px;
                padding: 20px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧮 台灣稅負概要試算器</h1>
            <p>輸入基本資料，快速估算您的稅負概況</p>
        </div>
        
        <div class="content">
            <div class="input-section">
                <h2 class="section-title">📊 基本資料輸入</h2>
                
                <div class="input-group">
                    <label for="annualIncome">年收入 (萬元)</label>
                    <input type="number" id="annualIncome" placeholder="例：100">
                </div>
                
                <div class="input-group">
                    <label for="dependents">扶養人數</label>
                    <input type="number" id="dependents" placeholder="例：2" min="0">
                </div>
                
                <div class="input-group">
                    <label for="elderlyDependents">扶養70歲以上人數</label>
                    <input type="number" id="elderlyDependents" placeholder="例：1" min="0">
                </div>
                
                <div class="input-group">
                    <label for="disabledDependents">身心障礙扶養人數</label>
                    <input type="number" id="disabledDependents" placeholder="例：0" min="0">
                </div>
                
                <div class="input-group">
                    <label for="preschoolChildren">學前幼兒人數 (5歲以下)</label>
                    <input type="number" id="preschoolChildren" placeholder="例：1" min="0">
                </div>
                
                <div class="input-group">
                    <label for="deductionType">扣除額類型</label>
                    <select id="deductionType">
                        <option value="standard">標準扣除額</option>
                        <option value="itemized">列舉扣除額</option>
                    </select>
                </div>
                
                <div class="input-group" id="itemizedAmount" style="display:none;">
                    <label for="itemizedDeduction">列舉扣除額總額 (萬元)</label>
                    <input type="number" id="itemizedDeduction" placeholder="例：15">
                </div>
                
                <div class="input-group">
                    <label for="maritalStatus">婚姻狀況</label>
                    <select id="maritalStatus">
                        <option value="single">單身</option>
                        <option value="married">已婚</option>
                    </select>
                </div>
                
                <div class="input-group">
                    <label for="houseValue">房屋評定現值 (萬元)</label>
                    <input type="number" id="houseValue" placeholder="例：80">
                    <small style="color: #666; font-size: 12px;">📌 注意：是房屋評定現值，非市價。通常為市價的1/10~1/5</small>
                </div>
                
                <div class="input-group">
                    <label for="houseSize">房屋坪數</label>
                    <input type="number" id="houseSize" placeholder="例：30">
                </div>
                
                <div class="input-group">
                    <label for="houseType">房屋使用性質</label>
                    <select id="houseType">
                        <option value="selfUse">自用住宅</option>
                        <option value="nonSelfUse">非自用住宅</option>
                        <option value="business">營業用</option>
                    </select>
                </div>
                
                <div class="input-group">
                    <label for="landValue">土地公告現值 (萬元)</label>
                    <input type="number" id="landValue" placeholder="例：300">
                </div>
                
                <div class="input-group">
                    <label for="landSize">土地坪數</label>
                    <input type="number" id="landSize" placeholder="例：10">
                </div>
                
                <div class="input-group">
                    <label for="landGainTax">土地增值稅相關</label>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 8px;">
                        <input type="number" id="previousLandValue" placeholder="前次現值 (萬元)">
                        <input type="number" id="currentLandValue" placeholder="本次現值 (萬元)">
                    </div>
                    <select id="landGainType" style="margin-top: 8px;">
                        <option value="general">一般土地</option>
                        <option value="selfUse">自用住宅一生一次</option>
                    </select>
                </div>
                
                <div class="input-group">
                    <label for="giftAmount">年度贈與金額 (萬元)</label>
                    <input type="number" id="giftAmount" placeholder="例：300">
                </div>
                
                <div class="input-group">
                    <label for="inheritanceAmount">遺產總額 (萬元)</label>
                    <input type="number" id="inheritanceAmount" placeholder="例：2000">
                </div>
                
                <div class="input-group">
                    <label for="inheritanceHeirs">繼承人數</label>
                    <input type="number" id="inheritanceHeirs" placeholder="例：3" min="1">
                </div>
                
                <div class="input-group">
                    <label for="carEngine">汽車排氣量 (cc)</label>
                    <input type="number" id="carEngine" placeholder="例：1998">
                </div>
                
                <div class="input-group">
                    <label for="carAge">汽車車齡 (年)</label>
                    <input type="number" id="carAge" placeholder="例：3" min="0">
                </div>
                
                <div class="input-group">
                    <label for="motorcycles">機車數量與排氣量</label>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 8px;">
                        <input type="number" id="motorcycle150" placeholder="150cc以下數量">
                        <input type="number" id="motorcycle150to250" placeholder="150-250cc數量">
                    </div>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 8px;">
                        <input type="number" id="motorcycle250plus" placeholder="250cc以上數量">
                        <input type="number" id="motorcycleElectric" placeholder="電動機車數量">
                    </div>
                </div>
                
                <button class="btn" onclick="calculateTax()">💰 計算稅負</button>
            </div>
            
            <div class="result-section">
                <h2 class="section-title">📋 稅負試算結果</h2>
                <div id="taxResults">
                    <p style="text-align: center; color: #7f8c8d; padding: 50px 0;">
                        請輸入左側資料並點擊「計算稅負」按鈕
                    </p>
                </div>
                
                <div class="disclaimer">
                    <strong>⚠️ 免責聲明：</strong>
                    此試算結果僅供參考，實際稅負應以國稅局核定為準。建議諮詢專業稅務人員或使用官方試算系統。
                </div>
            </div>
        </div>
    </div>

    <script>
        function calculateTax() {
            // 取得輸入值
            const annualIncome = parseFloat(document.getElementById('annualIncome').value) || 0;
            const dependents = parseInt(document.getElementById('dependents').value) || 0;
            const maritalStatus = document.getElementById('maritalStatus').value;
            const houseValue = parseFloat(document.getElementById('houseValue').value) || 0;
            const houseSize = parseFloat(document.getElementById('houseSize').value) || 0;
            const houseType = document.getElementById('houseType').value;
            const landValue = parseFloat(document.getElementById('landValue').value) || 0;
            const landSize = parseFloat(document.getElementById('landSize').value) || 0;
            const giftAmount = parseFloat(document.getElementById('giftAmount').value) || 0;
            const inheritanceAmount = parseFloat(document.getElementById('inheritanceAmount').value) || 0;
            const inheritanceHeirs = parseInt(document.getElementById('inheritanceHeirs').value) || 1;
            const elderlyDependents = parseInt(document.getElementById('elderlyDependents').value) || 0;
            const disabledDependents = parseInt(document.getElementById('disabledDependents').value) || 0;
            const preschoolChildren = parseInt(document.getElementById('preschoolChildren').value) || 0;
            const deductionType = document.getElementById('deductionType').value;
            const itemizedDeduction = parseFloat(document.getElementById('itemizedDeduction').value) || 0;
            const previousLandValue = parseFloat(document.getElementById('previousLandValue').value) || 0;
            const currentLandValue = parseFloat(document.getElementById('currentLandValue').value) || 0;
            const landGainType = document.getElementById('landGainType').value;
            const carEngine = parseFloat(document.getElementById('carEngine').value) || 0;
            const carAge = parseInt(document.getElementById('carAge').value) || 0;
            const motorcycle150 = parseInt(document.getElementById('motorcycle150').value) || 0;
            const motorcycle150to250 = parseInt(document.getElementById('motorcycle150to250').value) || 0;
            const motorcycle250plus = parseInt(document.getElementById('motorcycle250plus').value) || 0;
            const motorcycleElectric = parseInt(document.getElementById('motorcycleElectric').value) || 0;
            
            let results = [];
            let totalTax = 0;
            
            // 1. 綜合所得稅計算
            if (annualIncome > 0) {
                let incomeTaxResult = calculateIncomeTax(annualIncome, dependents, maritalStatus, elderlyDependents, disabledDependents, preschoolChildren, deductionType, itemizedDeduction);
                results.push({
                    name: '綜合所得稅',
                    amount: incomeTaxResult.tax,
                    details: `年收入 ${annualIncome}萬元，扶養${dependents}人`,
                    process: incomeTaxResult.process,
                    note: incomeTaxResult.note
                });
                totalTax += incomeTaxResult.tax;
            }
            
            // 2. 房屋稅計算
            if (houseValue > 0) {
                let houseTaxResult = calculateHouseTax(houseValue, houseType);
                results.push({
                    name: '房屋稅',
                    amount: houseTaxResult.tax,
                    details: `房屋評定現值 ${houseValue}萬元，${getHouseTypeText(houseType)}`,
                    process: houseTaxResult.process,
                    note: houseTaxResult.note
                });
                totalTax += houseTaxResult.tax;
            }
            
            // 3. 地價稅計算
            if (landValue > 0 && landSize > 0) {
                let landTaxResult = calculateLandTax(landValue, landSize);
                results.push({
                    name: '地價稅',
                    amount: landTaxResult.tax,
                    details: `土地現值 ${landValue}萬元，${landSize}坪`,
                    process: landTaxResult.process,
                    note: landTaxResult.note
                });
                totalTax += landTaxResult.tax;
            }
            
            // 4. 土地增值稅計算
            if (previousLandValue > 0 && currentLandValue > 0) {
                let landGainTaxResult = calculateLandGainTax(previousLandValue, currentLandValue, landGainType);
                results.push({
                    name: '土地增值稅',
                    amount: landGainTaxResult.tax,
                    details: `${landGainType === 'selfUse' ? '自用住宅' : '一般土地'}，增值 ${(currentLandValue - previousLandValue).toFixed(0)}萬元`,
                    process: landGainTaxResult.process,
                    note: landGainTaxResult.note
                });
                totalTax += landGainTaxResult.tax;
            }
            
            // 5. 贈與稅計算
            if (giftAmount > 0) {
                let giftTaxResult = calculateGiftTax(giftAmount);
                results.push({
                    name: '贈與稅',
                    amount: giftTaxResult.tax,
                    details: `年度贈與 ${giftAmount}萬元`,
                    process: giftTaxResult.process,
                    note: giftTaxResult.note
                });
                totalTax += giftTaxResult.tax;
            }
            
            // 6. 遺產稅計算
            if (inheritanceAmount > 0) {
                let inheritanceTaxResult = calculateInheritanceTax(inheritanceAmount, inheritanceHeirs, maritalStatus);
                results.push({
                    name: '遺產稅',
                    amount: inheritanceTaxResult.tax,
                    details: `遺產總額 ${inheritanceAmount}萬元，${inheritanceHeirs}位繼承人`,
                    process: inheritanceTaxResult.process,
                    note: inheritanceTaxResult.note
                });
                totalTax += inheritanceTaxResult.tax;
            }
            
            // 7. 汽車牌照稅計算
            if (carEngine > 0) {
                let carLicenseTaxResult = calculateCarLicenseTax(carEngine, carAge);
                results.push({
                    name: '汽車牌照稅',
                    amount: carLicenseTaxResult.tax,
                    details: `排氣量 ${carEngine}cc，車齡 ${carAge}年`,
                    process: carLicenseTaxResult.process,
                    note: carLicenseTaxResult.note
                });
                totalTax += carLicenseTaxResult.tax;
            }
            
            // 8. 機車牌照稅計算
            const totalMotorcycles = motorcycle150 + motorcycle150to250 + motorcycle250plus + motorcycleElectric;
            if (totalMotorcycles > 0) {
                let motorcycleLicenseTaxResult = calculateMotorcycleLicenseTax(motorcycle150, motorcycle150to250, motorcycle250plus, motorcycleElectric);
                results.push({
                    name: '機車牌照稅',
                    amount: motorcycleLicenseTaxResult.tax,
                    details: `共 ${totalMotorcycles}台機車`,
                    process: motorcycleLicenseTaxResult.process,
                    note: motorcycleLicenseTaxResult.note
                });
                totalTax += motorcycleLicenseTaxResult.tax;
            }
            
            displayResults(results, totalTax);
        }
        
        function calculateIncomeTax(income, dependents, maritalStatus, elderlyDependents, disabledDependents, preschoolChildren, deductionType, itemizedDeduction) {
            const incomeAmount = income * 10000; // 轉為元
            
            // 免稅額計算
            let exemption = 92000; // 本人
            let exemptionDetails = [`本人免稅額: 92,000元`];
            
            if (maritalStatus === 'married') {
                exemption += 92000; // 配偶
                exemptionDetails.push(`配偶免稅額: 92,000元`);
            }
            
            // 一般扶養親屬
            const regularDependents = Math.max(0, dependents - elderlyDependents);
            exemption += regularDependents * 92000;
            if (regularDependents > 0) {
                exemptionDetails.push(`一般扶養親屬 ${regularDependents}人: ${(regularDependents * 92000).toLocaleString()}元`);
            }
            
            // 70歲以上扶養親屬
            exemption += elderlyDependents * 138000;
            if (elderlyDependents > 0) {
                exemptionDetails.push(`70歲以上扶養親屬 ${elderlyDependents}人: ${(elderlyDependents * 138000).toLocaleString()}元`);
            }
            
            // 扣除額計算
            let deduction = 0;
            let deductionDetails = [];
            
            // 標準或列舉扣除額
            if (deductionType === 'itemized' && itemizedDeduction > 0) {
                deduction = itemizedDeduction * 10000;
                deductionDetails.push(`列舉扣除額: ${deduction.toLocaleString()}元`);
            } else {
                deduction = maritalStatus === 'married' ? 248000 : 124000;
                deductionDetails.push(`標準扣除額: ${deduction.toLocaleString()}元`);
            }
            
            // 薪資所得特別扣除額
            let salaryDeduction = Math.min(incomeAmount, 207000);
            deductionDetails.push(`薪資所得特別扣除額: ${salaryDeduction.toLocaleString()}元`);
            
            // 身心障礙特別扣除額
            let disabilityDeduction = disabledDependents * 207000;
            if (disabilityDeduction > 0) {
                deductionDetails.push(`身心障礙特別扣除額 ${disabledDependents}人: ${disabilityDeduction.toLocaleString()}元`);
            }
            
            // 幼兒學前特別扣除額
            let preschoolDeduction = preschoolChildren * 120000;
            if (preschoolDeduction > 0) {
                deductionDetails.push(`幼兒學前特別扣除額 ${preschoolChildren}人: ${preschoolDeduction.toLocaleString()}元`);
            }
            
            let totalDeduction = deduction + salaryDeduction + disabilityDeduction + preschoolDeduction;
            
            // 應納稅所得額
            let taxableIncome = Math.max(0, incomeAmount - exemption - totalDeduction);
            
            // 累進稅率計算
            let tax = 0;
            let taxDetails = [];
            
            if (taxableIncome <= 540000) {
                tax = taxableIncome * 0.05;
                taxDetails.push(`${taxableIncome.toLocaleString()}元 × 5% = ${tax.toLocaleString()}元`);
            } else if (taxableIncome <= 1210000) {
                tax = 540000 * 0.05 + (taxableIncome - 540000) * 0.12;
                taxDetails.push(`540,000元 × 5% + ${(taxableIncome - 540000).toLocaleString()}元 × 12% = ${tax.toLocaleString()}元`);
            } else if (taxableIncome <= 2420000) {
                tax = 540000 * 0.05 + 670000 * 0.12 + (taxableIncome - 1210000) * 0.20;
                taxDetails.push(`前兩級 + ${(taxableIncome - 1210000).toLocaleString()}元 × 20% = ${tax.toLocaleString()}元`);
            } else if (taxableIncome <= 4530000) {
                tax = 540000 * 0.05 + 670000 * 0.12 + 1210000 * 0.20 + (taxableIncome - 2420000) * 0.30;
                taxDetails.push(`前三級 + ${(taxableIncome - 2420000).toLocaleString()}元 × 30% = ${tax.toLocaleString()}元`);
            } else {
                tax = 540000 * 0.05 + 670000 * 0.12 + 1210000 * 0.20 + 2110000 * 0.30 + (taxableIncome - 4530000) * 0.40;
                taxDetails.push(`前四級 + ${(taxableIncome - 4530000).toLocaleString()}元 × 40% = ${tax.toLocaleString()}元`);
            }
            
            const process = `
                <strong>計算過程：</strong><br>
                1. 綜合所得總額: ${incomeAmount.toLocaleString()}元<br>
                2. 免稅額: ${exemption.toLocaleString()}元<br>
                &nbsp;&nbsp;${exemptionDetails.join('<br>&nbsp;&nbsp;')}<br>
                3. 扣除額: ${totalDeduction.toLocaleString()}元<br>
                &nbsp;&nbsp;${deductionDetails.join('<br>&nbsp;&nbsp;')}<br>
                4. 應納稅所得額: ${taxableIncome.toLocaleString()}元<br>
                5. 應納稅額: ${taxDetails.join('<br>&nbsp;&nbsp;')}
            `;
            
            const note = "採用2024年度稅率，實際稅額可能因各種優惠措施而有所差異";
            
            return {
                tax: Math.round(tax),
                process: process,
                note: note
            };
        }
        
        function calculateCarLicenseTax(engine, age) {
            let baseTax = 0;
            let category = "";
            
            // 依排氣量分級
            if (engine <= 500) {
                baseTax = 1620;
                category = "500cc以下";
            } else if (engine <= 600) {
                baseTax = 2160;
                category = "501-600cc";
            } else if (engine <= 1200) {
                baseTax = 4320;
                category = "601-1200cc";
            } else if (engine <= 1800) {
                baseTax = 7120;
                category = "1201-1800cc";
            } else if (engine <= 2400) {
                baseTax = 15210;
                category = "1801-2400cc";
            } else if (engine <= 3000) {
                baseTax = 28220;
                category = "2401-3000cc";
            } else if (engine <= 4200) {
                baseTax = 46170;
                category = "3001-4200cc";
            } else {
                baseTax = 69690;
                category = "4201cc以上";
            }
            
            // 車齡折舊
            let discountRate = 1.0;
            let discountText = "";
            
            if (age >= 10) {
                discountRate = 0.9;
                discountText = "10年以上車齡折舊10%";
            } else if (age >= 6) {
                discountRate = 0.95;
                discountText = "6-9年車齡折舊5%";
            } else {
                discountText = "無車齡折舊";
            }
            
            const tax = Math.round(baseTax * discountRate);
            
            const process = `
                <strong>計算過程：</strong><br>
                排氣量級距: ${category}<br>
                基本稅額: ${baseTax.toLocaleString()}元<br>
                車齡折舊: ${discountText}<br>
                應納稅額: ${baseTax.toLocaleString()}元 × ${(discountRate * 100).toFixed(0)}% = ${tax.toLocaleString()}元
            `;
            
            const note = "汽車牌照稅每年4月徵收，依排氣量和車齡計算";
            
            return {
                tax: tax,
                process: process,
                note: note
            };
        }
        
        function calculateMotorcycleLicenseTax(count150, count150to250, count250plus, countElectric) {
            let totalTax = 0;
            let details = [];
            
            // 150cc以下 (每台120元)
            if (count150 > 0) {
                const tax150 = count150 * 120;
                totalTax += tax150;
                details.push(`150cc以下 ${count150}台: ${count150} × 120元 = ${tax150.toLocaleString()}元`);
            }
            
            // 150-250cc (每台240元)
            if (count150to250 > 0) {
                const tax150to250 = count150to250 * 240;
                totalTax += tax150to250;
                details.push(`150-250cc ${count150to250}台: ${count150to250} × 240元 = ${tax150to250.toLocaleString()}元`);
            }
            
            // 250cc以上 (每台540元)
            if (count250plus > 0) {
                const tax250plus = count250plus * 540;
                totalTax += tax250plus;
                details.push(`250cc以上 ${count250plus}台: ${count250plus} × 540元 = ${tax250plus.toLocaleString()}元`);
            }
            
            // 電動機車 (每台120元)
            if (countElectric > 0) {
                const taxElectric = countElectric * 120;
                totalTax += taxElectric;
                details.push(`電動機車 ${countElectric}台: ${countElectric} × 120元 = ${taxElectric.toLocaleString()}元`);
            }
            
            const process = `
                <strong>計算過程：</strong><br>
                ${details.join('<br>')}
            `;
            
            const note = "機車牌照稅每年4月徵收，電動機車享優惠稅率";
            
            return {
                tax: totalTax,
                process: process,
                note: note
            };
        }
        
        function calculateHouseTax(houseValue, houseType) {
            const value = houseValue * 10000;
            let rate;
            let rateText;
            
            switch(houseType) {
                case 'selfUse':
                    rate = 0.012;
                    rateText = '1.2%';
                    break;
                case 'nonSelfUse':
                    rate = 0.024; // 取中間值
                    rateText = '2.4%';
                    break;
                case 'business':
                    rate = 0.03;
                    rateText = '3.0%';
                    break;
                default:
                    rate = 0.012;
                    rateText = '1.2%';
            }
            
            const tax = Math.round(value * rate);
            
            const process = `
                <strong>計算過程：</strong><br>
                房屋評定現值: ${value.toLocaleString()}元<br>
                適用稅率: ${rateText} (${getHouseTypeText(houseType)})<br>
                應納稅額: ${value.toLocaleString()}元 × ${rateText} = ${tax.toLocaleString()}元
            `;
            
            const note = "房屋稅每年5月徵收，使用房屋評定現值計算，非市價。評定現值通常為市價的10%-20%";
            
            return {
                tax: tax,
                process: process,
                note: note
            };
        }
        
        function calculateLandTax(landValue, landSize) {
            const totalValue = landValue * 10000;
            const rate = 0.01; // 簡化使用1%
            const tax = Math.round(totalValue * rate);
            
            const process = `
                <strong>計算過程：</strong><br>
                土地公告現值: ${totalValue.toLocaleString()}元<br>
                土地面積: ${landSize}坪<br>
                適用稅率: 1.0% (簡化計算)<br>
                應納稅額: ${totalValue.toLocaleString()}元 × 1.0% = ${tax.toLocaleString()}元
            `;
            
            const note = "地價稅每年11月徵收，實際稅率採累進制，此處為簡化計算";
            
            return {
                tax: tax,
                process: process,
                note: note
            };
        }
        
        function calculateLandGainTax(previousValue, currentValue, gainType) {
            const previousAmount = previousValue * 10000;
            const currentAmount = currentValue * 10000;
            const gain = currentAmount - previousAmount;
            
            if (gain <= 0) {
                return {
                    tax: 0,
                    process: "土地價值未增值，無需繳納土地增值稅",
                    note: "土地增值稅僅在土地移轉且有增值時徵收"
                };
            }
            
            // 計算增值倍數
            const gainMultiple = gain / previousAmount;
            let rate;
            let rateText;
            
            if (gainType === 'selfUse') {
                rate = 0.10; // 自用住宅一生一次優惠稅率
                rateText = '10%';
            } else {
                // 一般土地累進稅率（簡化）
                if (gainMultiple <= 1) {
                    rate = 0.20;
                    rateText = '20%';
                } else if (gainMultiple <= 2) {
                    rate = 0.30;
                    rateText = '30%';
                } else {
                    rate = 0.40;
                    rateText = '40%';
                }
            }
            
            const tax = Math.round(gain * rate);
            
            const process = `
                <strong>計算過程：</strong><br>
                前次移轉現值: ${previousAmount.toLocaleString()}元<br>
                本次移轉現值: ${currentAmount.toLocaleString()}元<br>
                增值金額: ${gain.toLocaleString()}元<br>
                增值倍數: ${gainMultiple.toFixed(2)}倍<br>
                適用稅率: ${rateText} (${gainType === 'selfUse' ? '自用住宅優惠' : '一般土地'})<br>
                應納稅額: ${gain.toLocaleString()}元 × ${rateText} = ${tax.toLocaleString()}元
            `;
            
            const note = gainType === 'selfUse' ? 
                "自用住宅優惠稅率一生限用一次，需符合相關條件" :
                "實際稅率依增值倍數採累進計算，此為簡化版本";
            
            return {
                tax: tax,
                process: process,
                note: note
            };
        }
        
        function calculateGiftTax(giftAmount) {
            const amount = giftAmount * 10000; // 轉為元
            const exemption = 2440000; // 免稅額244萬
            
            if (amount <= exemption) {
                return {
                    tax: 0,
                    process: `贈與金額 ${amount.toLocaleString()}元 ≤ 免稅額 ${exemption.toLocaleString()}元，無需繳納贈與稅`,
                    note: "每人每年贈與免稅額為244萬元"
                };
            }
            
            const taxableAmount = amount - exemption;
            let tax = 0;
            let taxDetails = "";
            
            // 累進稅率計算
            if (taxableAmount <= 25000000) { // 2500萬以下 10%
                tax = taxableAmount * 0.10;
                taxDetails = `${taxableAmount.toLocaleString()}元 × 10% = ${tax.toLocaleString()}元`;
            } else if (taxableAmount <= 50000000) { // 5000萬以下 15%
                tax = 25000000 * 0.10 + (taxableAmount - 25000000) * 0.15;
                taxDetails = `2,500萬元 × 10% + ${(taxableAmount - 25000000).toLocaleString()}元 × 15% = ${tax.toLocaleString()}元`;
            } else { // 5000萬以上 20%
                tax = 25000000 * 0.10 + 25000000 * 0.15 + (taxableAmount - 50000000) * 0.20;
                taxDetails = `2,500萬元 × 10% + 2,500萬元 × 15% + ${(taxableAmount - 50000000).toLocaleString()}元 × 20% = ${tax.toLocaleString()}元`;
            }
            
            const process = `
                <strong>計算過程：</strong><br>
                贈與總額: ${amount.toLocaleString()}元<br>
                免稅額: ${exemption.toLocaleString()}元<br>
                應課稅贈與額: ${taxableAmount.toLocaleString()}元<br>
                應納稅額: ${taxDetails}
            `;
            
            const note = "贈與稅採累進稅率，每年免稅額244萬元，夫妻間贈與免稅";
            
            return {
                tax: Math.round(tax),
                process: process,
                note: note
            };
        }
        
        function calculateInheritanceTax(inheritanceAmount, heirs, maritalStatus) {
            const amount = inheritanceAmount * 10000; // 轉為元
            const exemption = 13330000; // 免稅額1333萬
            
            // 扣除額計算
            let deductions = 0;
            let deductionDetails = [];
            
            if (maritalStatus === 'married') {
                deductions += 4930000; // 配偶扣除額493萬
                deductionDetails.push(`配偶扣除額: 4,930,000元`);
            }
            
            const childrenHeirs = heirs - (maritalStatus === 'married' ? 1 : 0);
            if (childrenHeirs > 0) {
                const childrenDeduction = childrenHeirs * 493000;
                deductions += childrenDeduction; 
                deductionDetails.push(`直系血親卑親屬扣除額 ${childrenHeirs}人: ${childrenDeduction.toLocaleString()}元`);
            }
            
            const taxableAmount = Math.max(0, amount - exemption - deductions);
            
            if (taxableAmount <= 0) {
                return {
                    tax: 0,
                    process: `遺產總額 ${amount.toLocaleString()}元 - 免稅額 ${exemption.toLocaleString()}元 - 扣除額 ${deductions.toLocaleString()}元 ≤ 0，無需繳納遺產稅`,
                    note: "遺產稅免稅額1,333萬元，另有配偶及直系血親扣除額"
                };
            }
            
            let tax = 0;
            let taxDetails = "";
            
            // 累進稅率計算
            if (taxableAmount <= 50000000) { // 5000萬以下 10%
                tax = taxableAmount * 0.10;
                taxDetails = `${taxableAmount.toLocaleString()}元 × 10% = ${tax.toLocaleString()}元`;
            } else if (taxableAmount <= 100000000) { // 1億以下 15%
                tax = 50000000 * 0.10 + (taxableAmount - 50000000) * 0.15;
                taxDetails = `5,000萬元 × 10% + ${(taxableAmount - 50000000).toLocaleString()}元 × 15% = ${tax.toLocaleString()}元`;
            } else { // 1億以上 20%
                tax = 50000000 * 0.10 + 50000000 * 0.15 + (taxableAmount - 100000000) * 0.20;
                taxDetails = `5,000萬元 × 10% + 5,000萬元 × 15% + ${(taxableAmount - 100000000).toLocaleString()}元 × 20% = ${tax.toLocaleString()}元`;
            }
            
            const process = `
                <strong>計算過程：</strong><br>
                遺產總額: ${amount.toLocaleString()}元<br>
                免稅額: ${exemption.toLocaleString()}元<br>
                扣除額: ${deductions.toLocaleString()}元<br>
                &nbsp;&nbsp;${deductionDetails.join('<br>&nbsp;&nbsp;')}<br>
                課稅遺產淨額: ${taxableAmount.toLocaleString()}元<br>
                應納稅額: ${taxDetails}
            `;
            
            const note = "遺產稅採累進稅率，另有喪葬費、債務等扣除項目，實際可能更低";
            
            return {
                tax: Math.round(tax),
                process: process,
                note: note
            };
        }
        
        function getHouseTypeText(type) {
            switch(type) {
                case 'selfUse': return '自用住宅';
                case 'nonSelfUse': return '非自用住宅';
                case 'business': return '營業用';
                default: return '自用住宅';
            }
        }
        
        function displayResults(results, totalTax) {
            const resultsDiv = document.getElementById('taxResults');
            let html = '';
            
            results.forEach(result => {
                html += `
                    <div class="tax-result">
                        <h3>${result.name}</h3>
                        <p>${result.details}</p>
                        <div class="tax-amount">約 ${result.amount.toLocaleString()} 元</div>
                        <div class="calculation-process">${result.process}</div>
                        <div class="tax-note">💡 ${result.note}</div>
                    </div>
                `;
            });
            
            html += `
                <div class="total-tax">
                    <h2>📊 年度總稅負估算</h2>
                    <div style="font-size: 2rem; font-weight: bold;">
                        ${totalTax.toLocaleString()} 元
                    </div>
                    <div style="margin-top: 10px; font-size: 14px; opacity: 0.8;">
                        以上為各項稅負概要計算，實際稅額請以官方核定為準
                    </div>
                </div>
            `;
            
            resultsDiv.innerHTML = html;
        }
        
        // 扣除額類型切換
        document.getElementById('deductionType').addEventListener('change', function() {
            const itemizedDiv = document.getElementById('itemizedAmount');
            if (this.value === 'itemized') {
                itemizedDiv.style.display = 'block';
            } else {
                itemizedDiv.style.display = 'none';
            }
        });
    </script>
</body>
</html>