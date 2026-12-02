CREATE TABLE "course_embeddings" (
	"course_id" integer PRIMARY KEY NOT NULL,
	"embedding" vector(768) NOT NULL,
	"model_name" text NOT NULL,
	"updated_at" timestamp DEFAULT now() NOT NULL
);
--> statement-breakpoint
ALTER TABLE "course_embeddings" ADD CONSTRAINT "course_embeddings_course_id_courses_id_fk" FOREIGN KEY ("course_id") REFERENCES "public"."courses"("id") ON DELETE cascade ON UPDATE no action;