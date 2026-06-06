google.charts.load('current', {'packages':['corechart']});
google.charts.setOnLoadCallback(setupPage_h);

function loadData_h(callback) {
    $.get("/api/data/error_h")
        .done(callback)
        .fail(function(error) {
            console.error("Error loading data:", error);
            // Handle the error appropriately, e.g., show an error message to the user.
        });
}

function drawChart_h(data) {
        let data_array = JSON.parse(data);
        // Update title and axis labels
        let max_val = 0;
        let min_val = 0;

        console.log(data_array);

        for (let i = 0; i < data_array.length; i++){
            console.log(data_array[i]);
            if(max_val < Math.max(...data_array[i])){
                max_val = Math.max(...data_array[i]);
            }
            if(min_val > Math.min(...data_array[i])){
                min_val = Math.min(...data_array[i]);        
            }
        }

        if (Math.abs(min_val) < max_val){
             val = max_val;
        }
        else{
            val = Math.abs(min_val);
        }

        console.log(max_val);
        let options = {
            title: 'Error',
            hAxis: {title: 'Latitud (m)', minValue: -val*1.5, maxValue: val*1.5},
            vAxis: {title: 'Longitud (m)', minValue: -val*1.5, maxValue: val*1.5},
            legend: 'none',
            width: 1200,
            height: 600
        };
        // Concatenate header and data arrays
        let data_array_with_headers = [['Latitud', 'Longitud']].concat(data_array);

        // Create data table
        let dataTable = google.visualization.arrayToDataTable(data_array_with_headers);

        // Create ScatterChart
        let chart = new google.visualization.ScatterChart(document.getElementById('chart_div_h'));

        // Draw chart
        chart.draw(dataTable, options);

    };

function setupPage_h(){
    loadData_h(drawChart_h);
    setTimeout(setupPage_h, 2000);
}
    
