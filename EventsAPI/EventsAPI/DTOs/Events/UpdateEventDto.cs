namespace EventsAPI.DTOs.Events
{
    public class UpdateEventDto
    {
        public string? Name { get; set; }
        public string? Description { get; set; }
        public DateTime? DateTime { get; set; }
        public string? Location { get; set; }
        public DateTime? RegistrationDeadline { get; set; }
    }
}