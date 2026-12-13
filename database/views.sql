CREATE VIEW sales_detail AS
SELECT s.order_id,s.date,substr(s.date,1,7)||'-01' AS month,s.customer_id,c.region,p.product,p.category,s.quantity,
round(s.quantity*p.price*(1-s.discount),2) AS revenue,
round(s.quantity*p.price*(1-s.discount)-s.quantity*p.price*s.cost_ratio,2) AS profit
FROM sales s JOIN products p ON s.product_id=p.product_id JOIN customers c ON s.customer_id=c.customer_id;
