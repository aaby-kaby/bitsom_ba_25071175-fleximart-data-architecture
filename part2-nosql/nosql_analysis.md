# NoSQL Database Analysis

## Section A: Limitations of RDBMS

Relational Database Management Systems (RDBMS) like MySQL or PostgreSQL are excellent for structured data with fixed schemas, but they face significant challenges with the requirements of a modern, diverse product catalog:

1.  **Rigid Schema for Diverse Products**: In an RDBMS, all rows in a table must adhere to the same schema. However, products like laptops (RAM, Processor) and shoes (Size, Color) have completely different attributes. Storing these in a single table requires either a sparse table with many NULL columns or a complex EAV (Entity-Attribute-Value) model, which is inefficient to query and hard to maintain.
2.  **Frequent Schema Changes**: Adding a new product category with unique attributes (e.g., "Drones" with "Flight Time") requires `ALTER TABLE` commands to add columns. This locks the table, causing downtime in large databases, and requires updating the application code to handle the new schema.
3.  **Nested Data Complexity**: Storing customer reviews in an RDBMS typically requires a separate `reviews` table joined by a foreign key. Retrieving a product with all its reviews requires expensive JOIN operations. If we want to store nested structures like "specifications" which vary by product, RDBMS struggles without using JSON columns, which defeats the purpose of strict relational modeling.

## Section B: NoSQL Benefits (MongoDB)

MongoDB, a document-oriented NoSQL database, addresses these challenges effectively:

1.  **Flexible Schema**: MongoDB uses BSON (Binary JSON) documents. Each document in a collection can have a different structure. We can store a laptop with "ram" and "cpu" fields and a shoe with "size" and "material" fields in the same `products` collection without any schema conflicts.
2.  **Embedded Documents**: MongoDB allows embedding related data directly within the parent document. We can store `reviews` as an array of objects inside the `product` document. This eliminates the need for JOINs, allowing us to fetch a product and all its reviews in a single, fast read operation.
3.  **Horizontal Scalability**: MongoDB is designed for horizontal scaling (sharding). As the product catalog grows to millions of items, we can distribute the data across multiple servers (shards) seamlessly. RDBMS typically relies on vertical scaling (buying a bigger server), which has a hard limit and is expensive.

## Section C: Trade-offs

While MongoDB offers flexibility, it comes with trade-offs compared to RDBMS:

1.  **Lack of Multi-Document Transactions**: While MongoDB supports multi-document transactions in recent versions, they are performance-heavy and not as robust or mature as ACID transactions in RDBMS. Complex operations involving inventory updates across multiple collections are safer in an RDBMS.
2.  **Data Consistency and Duplication**: In a denormalized model (e.g., embedding user details in reviews), updating a user's name requires updating it in every review they've written across all products. In an RDBMS, you update it once in the `users` table. This can lead to data inconsistency if not managed carefully.
