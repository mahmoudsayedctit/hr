// Capture the form submit button
$("#decline_submit_button_id").click(function(event){
  event.preventDefault();
  // Get form data
  var form_data = $("#contactForm1").serialize();
  console.log('form_data',form_data)
  var errmsg = $('#error_msg');
  // Sending a POST request to Moyasar API using AJAX
  $.ajax({
//  url: "https://api.moyasar.com/v1/payments",
  url: "http:/localhost:8015/payment/moyasar/test111",
  type: "POST",
  data: form_data,
  dataType: "json",
})
// uses `.done` callback to handle a successful AJAX request
.done(function(data) {
console.log(data)
}
})
//.fail(function (data) {
//                    console.log('An error occurred.');
//                console.log(data);
//                errmsg.text(' حدث خطأ فى ادخال البيانات او الرصيد غير كافي');
//                });
//});
//
//
//
////    console.log('hi ....');
////    var frm = $('#contactForm1');
////    var errmsg = $('#error_msg');
////    frm.submit(function (e) {
////
////        e.preventDefault();
//
//        $.ajax({
//            type: frm.attr('method'),
//            url: frm.attr('action'),
//            data: frm.serialize(),
//            success: function (data) {
//                console.log('Submission was successful.');
//                console.log(data);
//            },
//            error: function (data) {
//                console.log('An error occurred.');
//                console.log(data);
//                errmsg.text(' حدث خطأ فى ادخال البيانات او الرصيد غير كافي');
//
//            },
//        });
//    });
